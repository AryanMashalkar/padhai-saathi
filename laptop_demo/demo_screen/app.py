"""The Padhai Saathi app: python demo_screen/app.py   (add --lan to open it on a phone too)

Serves the web page from the same address as the real API. Every child here is SIMULATED.
The page is given the class tokens so that nobody has to log in: use it for demos only.
"""
import argparse
import itertools
import socket
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from fastapi import HTTPException, Request  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from padhai.api import create_app  # noqa: E402
from padhai.content import load_pack  # noqa: E402
from padhai.db import connect  # noqa: E402
from padhai.followup import FAMILY  # noqa: E402
from padhai.registry import create_class  # noqa: E402

# The wrong habit of each simulated classmate. None: answers correctly.
HABITS = ["no_regroup", "no_regroup", "no_regroup", "small_from_large", "small_from_large", "ekon", None, None]
IST = timezone(timedelta(hours=5, minutes=30))
SHEET_SKILLS = ["m_count_100", "m_place_value", "m_add_no_carry", "m_add_carry", "m_sub_borrow"]
AUDIO = HERE / "audio"  # recordings by the team; kept across restarts


def build(db_path: Path, composer=None):
    db_path.parent.mkdir(exist_ok=True)
    for old in db_path.parent.glob(db_path.name + "*"):
        old.unlink()
    pack = load_pack()
    app = create_app(db_path, pack, composer=composer)
    client = TestClient(app)
    state: dict = {}

    def call(method, path, token, body=None):
        reply = client.request(method, path, headers={"Authorization": f"Bearer {token}"}, json=body)
        reply.raise_for_status()
        return reply.json() if reply.content else None

    def child(teacher):
        code = call("POST", "/v1/learners", teacher, {"grade": 4})["learner_code"]
        consent = {"guardian": "mother", "method": "signed_paper_form", "notice_version": "v1"}
        call("POST", f"/v1/learners/{code}/consent", teacher, consent)
        return code

    def answer(device, sequence, code, item, option, when):
        event = {"event_id": str(uuid4()), "learner_code": code, "item_id": item.id, "chosen_option": option,
                 "occurred_at": when.isoformat(), "sequence": next(sequence)}
        call("POST", "/v1/sync", device, {"events": [event]})

    def new_class(habits):
        """A simulated class that practised two days ago."""
        now = datetime.now(timezone.utc)
        connection = connect(db_path)
        try:
            _, teacher = create_class(connection, now)
        finally:
            connection.close()
        device = call("POST", "/v1/class/devices", teacher)["token"]
        sequence = itertools.count(1)
        for habit in habits:
            code = child(teacher)
            for minute in range(12):
                item = pack.items[call("GET", f"/v1/learners/{code}/next-item", device)["item"]["id"]]
                option = next((o.id for o in item.options if habit and o.misconception == habit), item.answer)
                answer(device, sequence, code, item, option, now - timedelta(days=2) + timedelta(minutes=minute))
        return teacher, device, sequence

    def reset():
        """A new simulated class, with one child who has not answered anything yet."""
        teacher, device, sequence = new_class(HABITS)
        state.update(teacher=teacher, device=device, hero=child(teacher), sequence=sequence)

    sheet = [item for skill in SHEET_SKILLS for item in pack.items_for(skill)[:2]]
    schools: list = []
    AUDIO.mkdir(exist_ok=True)

    @app.get("/demo/extras")
    def extras():
        """The paper sheet, the new family text and which questions have a recording."""
        return {"sheet": [item.for_child() for item in sheet], "family": FAMILY,
                "recorded": sorted(f.stem for f in AUDIO.glob("*.webm"))}

    @app.post("/demo/paper")
    def paper(body: dict):
        """A teacher types in one child's paper sheet."""
        code, answers = body.get("learner"), body.get("answers") or {}
        known = [c["learner_code"] for c in call("GET", "/v1/learners", state["teacher"])]
        chosen = [(item, answers[item.id]) for item in sheet if answers.get(item.id) in [o.id for o in item.options]]
        if code not in known or not chosen:
            raise HTTPException(422, "choose_a_child_and_answers")
        for item, option in chosen:
            answer(state["device"], state["sequence"], code, item, option, datetime.now(timezone.utc))
        return call("GET", f"/v1/learners/{code}/diagnosis?subject=maths", state["teacher"])

    @app.post("/demo/audio/{item_id}", status_code=204)
    async def save_audio(item_id: str, request: Request):
        if request.client.host != "127.0.0.1":
            raise HTTPException(403, "record_on_the_laptop")
        data = await request.body()
        spoken = set(pack.items) | {f"hint_{skill}" for skill in pack.skills} | {"praise"}
        if item_id not in spoken or not data:
            raise HTTPException(404, "unknown_item")
        (AUDIO / f"{item_id}.webm").write_bytes(data)

    @app.get("/demo/schools")
    def school_view():
        """Four SIMULATED schools, each a real class in the engine, summed up for a block officer."""
        if not schools:
            for number, habits in enumerate((
                ["no_regroup"] * 4 + ["ekon", None],
                ["small_from_large"] * 4 + ["no_regroup", None],
                ["ekon"] * 3 + ["digits_swapped"] * 2 + [None],
                ["no_regroup"] * 2 + ["small_from_large"] * 2 + [None] * 2,
            ), start=1):
                schools.append((f"Simulated school {number}", new_class(habits)[0], len(habits)))
        return [{"school": name, "children": size,
                 "groups": [{"skill": g["root_skill_name"], "children": len(g["learners"])}
                            for g in call("GET", "/v1/class/groups", teacher)]}
                for name, teacher, size in schools]

    app.mount("/audio", StaticFiles(directory=AUDIO), name="audio")

    @app.get("/demo/config")
    def config():
        return {"teacher": state["teacher"], "hero": state["hero"], "today": datetime.now(IST).date().isoformat()}

    @app.post("/demo/reset")
    def new_story():
        reset()
        return config()

    @app.post("/demo/after-session")
    def after_session():
        """SIMULATE the first group after the teacher's session: all but the last child now get it right."""
        groups = call("GET", "/v1/class/groups", state["teacher"])
        if not groups:
            return {"simulated": 0}
        # the live child answered today, so a "since today" comparison would mix before and after
        skill, members = groups[0]["root_skill"], [c for c in groups[0]["learners"] if c != state["hero"]]
        items = pack.items_for(skill)[:3]
        for number, code in enumerate(members):
            stuck = number == len(members) - 1
            for item in items:
                option = next(o.id for o in item.options if (o.id != item.answer) == stuck)
                answer(state["device"], state["sequence"], code, item, option, datetime.now(timezone.utc))
        return {"simulated": len(members), "skill": skill, "learners": members}

    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")

    @app.get("/")
    def page():
        return FileResponse(HERE / "static" / "index.html")

    reset()
    return app


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lan", action="store_true", help="let a phone on the same Wi-Fi open the app")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--model", help="name of a local model that rewords lesson cards, e.g. gemma3:1b")
    parser.add_argument("--model-url", default="http://127.0.0.1:11434", help="Ollama's address")
    args = parser.parse_args()
    import uvicorn

    composer = None
    if args.model:
        from padhai.llm import ModelCardText

        composer = ModelCardText(args.model_url, args.model)
        print("WARNING: model rewording is experimental and can teach wrong maths. Do not show it to children.")
    app = build(HERE / "data" / "demo.db", composer)
    print(f"\nOpen on this laptop:  http://127.0.0.1:{args.port}")
    if args.lan:
        probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            probe.connect(("10.255.255.255", 1))
            print(f"Open on a phone:      http://{probe.getsockname()[0]}:{args.port}/#child")
        except OSError:
            print("Run ipconfig to find this laptop's address.")
        finally:
            probe.close()
        print("Anyone on this Wi-Fi can use it. Simulated data only.")
    uvicorn.run(app, host="0.0.0.0" if args.lan else "127.0.0.1", port=args.port, access_log=False)


if __name__ == "__main__":
    main()
