"""Make phone/PadhaiSaathi_all_devices.html, one file that runs with no laptop: python phone/build.py"""
import base64
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def build() -> Path:
    content, english = ROOT / "content", read(HERE / "english.json")
    family = read(ROOT / "padhai" / "family.json")
    data = {name: read(content / f"{name}.json") for name in ("skills", "misconceptions", "items", "lessons")}
    data = {name: value if isinstance(value, list) else value[name] for name, value in data.items()}
    order = {skill["id"]: skill for skill in data["skills"]}
    sys.path.insert(0, str(ROOT))
    from padhai.content import load_pack

    data["skills"] = [order[s] for s in load_pack().skills] + english["skills"]  # learning order, as the laptop uses
    data["misconceptions"] += english["misconceptions"]
    data["items"] += english["items"]
    data["hints"] = {k: v["hint"] for k, v in family.items()} | english["hints"]
    data["hindi"] = read(HERE / "hindi.json")
    sys.path.insert(0, str(HERE))
    import library

    extra = library.build()
    for name in ("skills", "misconceptions", "items"):
        data[name] += extra[name]
    data["hints"] |= extra["hints"]
    # the team's own recordings (from the app's "Record voice" page) travel inside the file
    data["audio"] = {f.stem: "data:audio/webm;base64," + base64.b64encode(f.read_bytes()).decode()
                     for f in sorted((ROOT / "demo_screen" / "audio").glob("*.webm"))}
    page = (HERE / "template.html").read_text(encoding="utf-8")
    page = page.replace("/*ENGINE*/", (HERE / "engine.js").read_text(encoding="utf-8"))
    page = page.replace("/*VOICE*/", (ROOT / "demo_screen" / "static" / "voice.js").read_text(encoding="utf-8"))
    page = page.replace("/*IMPORT*/", (HERE / "import.js").read_text(encoding="utf-8"))
    page = page.replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    out = HERE / "PadhaiSaathi_all_devices.html"
    out.write_text(page, encoding="utf-8")
    return out


if __name__ == "__main__":
    print(build())
    print(len(list((ROOT / "demo_screen" / "audio").glob("*.webm"))), "recordings included")
