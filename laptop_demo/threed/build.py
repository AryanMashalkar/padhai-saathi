"""Make threed/PadhaiSaathi_3D.html, one offline file: python threed/build.py (run `npm ci` in threed/ once first)."""
import base64
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # this build only reads the other folders
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE / "src"), str(ROOT)]

import extra  # noqa: E402
from padhai import ask, safety  # noqa: E402
from padhai.content import load_pack  # noqa: E402


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def brain_data(pack, more) -> dict:
    """What brain.mjs needs, taken from the laptop's own modules so there is one copy of it."""
    cards = [{"id": c.id, "skill": c.skill, "title": c.title.model_dump(), "body": c.body.model_dump(),
              "keywords": list(c.keywords)} for c in pack.cards.values()]
    activity = {c["skill"]: c["activity"] for c in read(ROOT / "content" / "lessons.json")}
    for card in cards:
        card["activity"] = activity[card["skill"]]
    return {"unsafe": safety._UNSAFE.pattern, "ordinary": safety._ORDINARY.pattern, "stop": sorted(ask.STOP_WORDS),
            "safetyReply": ask.SAFETY_REPLY, "helpline": ask.HELPLINE, "noMatch": ask.NO_MATCH_REPLY,
            "cards": cards, "extraCards": more,
            "appUnsafe": extra.APP_UNSAFE, "filler": extra.FILLER, "core": extra.CORE, "near": extra.NEAR}


def data() -> dict:
    pack, added = load_pack(), extra.build()
    family = read(ROOT / "padhai" / "family.json")
    misconceptions = read(ROOT / "content" / "misconceptions.json")
    return {
        "skills": [s.model_dump() for s in pack.skills.values()] + added["skills"],
        "items": read(ROOT / "content" / "items.json") + added["items"],
        "misconceptions": misconceptions,
        "hints": {k: v["hint"] for k, v in family.items()} | added["hints"],
        "brain": brain_data(pack, added["cards"]),
        # the team's own recordings (from the laptop app's "Record voice" page) travel inside the file
        "audio": {f.stem: "data:audio/webm;base64," + base64.b64encode(f.read_bytes()).decode()
                  for f in sorted((ROOT / "demo_screen" / "audio").glob("*.webm"))},
    }


def bundle() -> str:
    esbuild = HERE / "node_modules" / "esbuild" / "bin" / "esbuild"
    if not esbuild.exists():
        sys.exit("Run `npm ci` inside threed/ first (needs the network once).")
    command = [str(esbuild), str(HERE / "src" / "main.mjs"), "--bundle", "--minify", "--format=iife",
               "--target=chrome87,safari15", "--charset=utf8", "--legal-comments=inline"]
    if sys.platform == "win32":
        command.insert(0, shutil.which("node"))
    return subprocess.run(command, check=True, capture_output=True, encoding="utf-8").stdout


def build() -> Path:
    page = (HERE / "src" / "template.html").read_text(encoding="utf-8")
    values = {
        "/*ENGINE*/": (ROOT / "phone" / "engine.js").read_text(encoding="utf-8"),
        "/*DATA*/": json.dumps(data(), ensure_ascii=False).replace("<", "\\u003c"),
        "/*APP*/": bundle().replace("</script", "<\\/script"),
    }
    for marker, value in values.items():
        before, after = page.split(marker)
        page = before + value + after
    out = HERE / "PadhaiSaathi_3D.html"
    out.write_text(page, encoding="utf-8")
    return out


if __name__ == "__main__":
    path = build()
    print(path, f"{path.stat().st_size / 1024:.0f} KB")
    print(len(list((ROOT / "demo_screen" / "audio").glob("*.webm"))), "recordings included")
