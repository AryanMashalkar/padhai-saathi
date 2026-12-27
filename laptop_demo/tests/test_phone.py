"""The phone app carries its own copy of the rules. It must agree with the laptop."""
import json
import random
import shutil
import subprocess
import unittest
from pathlib import Path

from padhai.content import load_pack
from padhai.diagnosis import diagnose
from padhai.learner import Attempt
from padhai.next_item import choose_next

ROOT = Path(__file__).resolve().parent.parent


def cases(pack, number):
    """Made-up children who follow a habit, guess or slip, answering the questions the laptop picks."""
    rng = random.Random(5)
    habits = [None, *pack.misconceptions]
    for case in range(number):
        habit, noise, grade = rng.choice(habits), rng.choice([0, 0.1, 0.35, 1]), rng.choice([3, 4, 5])
        subject = "reading" if case % 7 == 0 else "maths"
        weak = rng.choice(list(pack.skills))
        history = []
        for step in range(rng.randint(1, 24)):
            if rng.random() < 0.15:
                item = rng.choice(list(pack.items.values()))
            else:
                item = choose_next(history, pack, grade, subject).item
            option = next((o for o in item.options if habit and o.misconception == habit), item.option(item.answer))
            if rng.random() < noise or item.skill == weak:
                option = rng.choice(item.options)
            history.append(Attempt(f"{step:04}", item.id, item.skill, option.id == item.answer, option.misconception,
                                   f"2026-12-26T{step:04}", "d", step + 1))
        yield history, grade, subject


@unittest.skipUnless(shutil.which("node"), "needs Node.js")
class PhoneEngineTest(unittest.TestCase):
    def test_same_diagnosis_and_next_question_as_the_laptop(self):
        pack = load_pack()
        data = {
            "skills": [s.model_dump() for s in pack.skills.values()],
            "items": [i.model_dump() for i in pack.items.values()],
            "misconceptions": [m.model_dump() for m in pack.misconceptions.values()],
        }
        made = list(cases(pack, 1500))
        sent = [{"grade": g, "subject": s, "h": [
            {"item": a.item_id, "skill": a.skill_id, "right": a.is_correct, "mis": a.misconception_id} for a in h
        ]} for h, g, s in made]
        script = (
            "const input = JSON.parse(require('fs').readFileSync(0));"
            f"const e = require({json.dumps(str(ROOT / 'phone' / 'engine.js'))})(input.data);"
            "console.log(JSON.stringify(input.cases.map((c) => {"
            " const taught = new Set(input.data.skills.filter((s) => s.grade <= c.grade).map((s) => s.id));"
            " const d = e.diagnose(c.h.filter((a) => taught.has(a.skill)), c.subject);"
            " const n = e.nextItem(c.h, c.grade, c.subject);"
            " return [d.status, d.root_skill, d.misconception, d.check_next, d.explanation.mr, d.explanation.en,"
            "  d.other_roots.map((o) => o.root_skill), n.item.id, n.reason]; })));"
        )
        run = subprocess.run(["node", "-e", script], input=json.dumps({"data": data, "cases": sent}),
                             capture_output=True, text=True, encoding="utf-8", check=True)
        for (history, grade, subject), phone in zip(made, json.loads(run.stdout), strict=True):
            d = diagnose(history, pack, subject, pack.taught(grade))
            n = choose_next(history, pack, grade, subject)
            laptop = [d.status, d.root_skill, d.misconception, d.check_next, d.explanation["mr"], d.explanation["en"],
                      [o.root_skill for o in d.other_roots], n.item.id, n.reason]
            self.assertEqual(phone, laptop, [(a.item_id, a.is_correct) for a in history])


if __name__ == "__main__":
    unittest.main()
