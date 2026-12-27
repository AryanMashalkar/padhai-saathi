"""A two-minute story on SYNTHETIC children: python -m padhai.demo

Everything goes through the real HTTP API and a real temporary database. Nothing is scripted except
how the pretend children answer: each has one wrong habit and otherwise answers correctly.
"""
import itertools
import random
import shutil
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import UUID

from fastapi.testclient import TestClient

from .api import create_app
from .content import Item, load_pack
from .db import connect
from .diagnosis import STRONG
from .registry import create_class

NOW = datetime(2026, 12, 28, 4, 30, tzinfo=timezone.utc)  # 10:00 in India
QUESTIONS_EACH = 12
# The wrong habit of each pretend child. None: answers everything correctly.
HABITS = ["no_regroup", "no_regroup", "no_regroup", "small_from_large", "small_from_large", "ekon", None, None]


class Demo:
    def __init__(self, folder: Path):
        self.pack = load_pack()
        self.path = folder / "demo.db"
        self.sequence = itertools.count(1)  # all the pretend children share one tablet
        self.random = random.Random(7)  # the same story every time, except the random learner codes
        self.client = TestClient(create_app(self.path, self.pack, clock=lambda: NOW))

    def new_class(self) -> tuple[dict, dict]:
        """Return the (teacher, device) request headers of a new class."""
        connection = connect(self.path)
        try:
            _, token = create_class(connection, NOW)
        finally:
            connection.close()
        teacher = {"Authorization": f"Bearer {token}"}
        device = self.call("POST", "/v1/class/devices", teacher)["token"]
        return teacher, {"Authorization": f"Bearer {device}"}

    def call(self, method: str, path: str, headers: dict, body: dict | None = None):
        response = self.client.request(method, path, headers=headers, json=body)
        response.raise_for_status()
        return response.json() if response.content else None

    def child(self, teacher: dict, grade: int = 4, consent: bool = True) -> str:
        code = self.call("POST", "/v1/learners", teacher, {"grade": grade})["learner_code"]
        if consent:
            self.give_consent(teacher, code)
        return code

    def give_consent(self, teacher: dict, code: str) -> None:
        body = {"guardian": "mother", "method": "signed_paper_form", "notice_version": "v1"}
        self.call("POST", f"/v1/learners/{code}/consent", teacher, body)

    def event(self, code: str, item: Item, option: str, minute: int) -> dict:
        return {
            "event_id": str(UUID(int=self.random.getrandbits(128), version=4)),
            "learner_code": code,
            "item_id": item.id,
            "chosen_option": option,
            "occurred_at": (NOW - timedelta(minutes=60 - minute)).isoformat(),
            "sequence": next(self.sequence),
        }

    def practise(self, device: dict, code: str, habit: str | None, count: int) -> list[dict]:
        """The child answers what the server asks. Return the attempt events."""
        events = []
        for minute in range(count):
            item, option = self.answer_next(device, code, habit)
            events.append(self.event(code, item, option, minute))
            self.sync(device, events[-1:])
        return events

    def answer_next(self, device: dict, code: str, habit: str | None) -> tuple[Item, str]:
        """Ask the server for a question. The child follows the habit if it fits, else is right."""
        reply = self.call("GET", f"/v1/learners/{code}/next-item", device)
        item = self.pack.items[reply["item"]["id"]]
        return item, next((o.id for o in item.options if habit and o.misconception == habit), item.answer)

    def sync(self, device: dict, events: list[dict]) -> list[dict]:
        return self.call("POST", "/v1/sync", device, {"events": events})["results"]

    def save_copy(self) -> None:
        shutil.copyfile(self.path, self.path.with_name("before.db"))

    def replay_shuffled(self, events: list[dict], teacher: dict, device: dict) -> tuple[dict, dict]:
        """Send every event twice, shuffled, to the saved copy. Return status counts and heatmap."""
        path = self.path.with_name("copy.db")
        shutil.copyfile(self.path.with_name("before.db"), path)
        client = TestClient(create_app(path, self.pack, clock=lambda: NOW))
        order = self.random.sample(events * 2, len(events) * 2)
        counts = Counter()
        for start in range(0, len(order), 9):
            reply = client.post("/v1/sync", headers=device, json={"events": order[start : start + 9]})
            counts.update(result["status"] for result in reply.json()["results"])
        return dict(sorted(counts.items())), client.get("/v1/class/heatmap", headers=teacher).json()


def title(text: str) -> None:
    print(f"\n--- {text} ---")


def main() -> None:
    # ignore_cleanup_errors: a virus scanner may hold the file for a moment on Windows
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        tell(Demo(Path(folder)))


def tell(demo: Demo) -> None:
    pack = demo.pack
    print("PADHAI SAATHI. SYNTHETIC DEMO: these are pretend children, NOT pilot results.")
    print(f"Content pack {pack.info.version}: {pack.info.review_status}. No internet is used.")
    teacher, device = demo.new_class()

    title("1. No guardian consent, no data")
    hero = demo.child(teacher, consent=False)
    first = pack.items["m_add_carry_p1"]
    wrong = next(o for o in first.options if o.misconception == "no_regroup")
    result = demo.sync(device, [demo.event(hero, first, wrong.id, 0)])[0]
    print(f"Child {hero} answers before consent: {result['status']} ({result['reason']}).")
    demo.give_consent(teacher, hero)
    print("The guardian's signed form is recorded. Now the child can start.")

    title("2. One wrong answer is a clue, not a verdict")
    demo.sync(device, [demo.event(hero, first, wrong.id, 0)])
    print(f"{first.prompt.mr}  The child picks {wrong.text}. A quiz app would say 'wrong' and move on.")
    print("Diagnosis:", demo.call("GET", f"/v1/learners/{hero}/diagnosis", teacher)["explanation"]["en"])

    title("3. The next questions walk back to the root cause")
    for minute in range(1, 20):
        found = demo.call("GET", f"/v1/learners/{hero}/diagnosis", teacher)
        if found["status"] == STRONG:
            break
        item, option = demo.answer_next(device, hero, "no_regroup")
        demo.sync(device, [demo.event(hero, item, option, minute)])
        mark = "right" if option == item.answer else "wrong"
        print(f"[{pack.skills[item.skill].name.en}] {item.prompt.mr}  {item.option(option).text}  ({mark})")
    print("ROOT CAUSE:", found["explanation"]["mr"])
    print("           ", found["explanation"]["en"])
    print(f"Status: {found['status']}, backed by {len(found['evidence'])} recorded answers.")

    title("4. A tablet was offline: answers arrive late, shuffled and repeated")
    others = [(demo.child(teacher), habit) for habit in HABITS]
    demo.save_copy()
    events = [e for code, habit in others for e in demo.practise(device, code, habit, QUESTIONS_EACH)]
    expected = demo.call("GET", "/v1/class/heatmap", teacher)
    print(f"{len(others)} children give {len(events)} answers. Five copies of the laptop's database, taken before")
    print("they started, now get every answer twice, each copy in a different random order, 9 at a time.")
    for number in range(1, 6):
        counts, record = demo.replay_shuffled(events, teacher, device)
        print(f"  copy {number}: {counts}  same class record: {record == expected}")
    changed = events[0] | {"chosen_option": "a" if events[0]["chosen_option"] != "a" else "b"}
    print("Same event id, different answer:", demo.sync(device, [changed])[0]["reason"])
    _, other_device = demo.new_class()
    print("A tablet from another class writes here:", demo.sync(other_device, [events[0]])[0]["reason"])

    title("5. A child asks for help")
    for question in ("हातचा म्हणजे काय?", "भारताचे पंतप्रधान कोण आहेत?", "मला घरी मारतात"):
        reply = demo.call("POST", "/v1/ask", device, {"question": question})
        source = f" [card: {reply['card']['id']}]" if reply["card"] else ""
        print(f"{question}\n   {reply['kind']}{source}: {reply['text']['mr']}")
    print("Lesson text is looked up, not generated. Questions are never stored.")

    title("6. The teacher's 15 minutes for tomorrow")
    plan = demo.call("GET", "/v1/class/plan", teacher)
    group = plan["group"]
    print(f"{plan['date']}: {len(group['learners'])} children need '{group['root_skill_name']['en']}'.")
    for step in plan["steps"]:
        print(f" {step['minutes']} min  {step['mr']}\n        {step['en']}")
    for other in plan["waiting"]:
        print(f" Next: {len(other['learners'])} child(ren), '{other['root_skill_name']['en']}'")
        if other["misconception_name"]:
            print(f"       {other['misconception_name']['en']}")

    title("7. The right to be forgotten")
    demo.call("DELETE", f"/v1/learners/{hero}", teacher)
    gone = hero not in [c["learner_code"] for c in demo.call("GET", "/v1/learners", teacher)]
    print(f"Child {hero} and every answer erased: {gone}.")
    print("\nPilot results: none yet. No real child has used this. The measurement code is ready and tested.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
