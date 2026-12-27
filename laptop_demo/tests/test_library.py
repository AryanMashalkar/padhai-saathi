"""The extra topics: every maths answer is worked out again here, and no hint gives an answer away."""
import re
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "phone"))
import library  # noqa: E402

from padhai.followup import states  # noqa: E402

DATA = library.build()


def right(item):
    return next(o["text"] for o in item["options"] if o["id"] == item["answer"])


def work_out(prompt):
    if m := re.fullmatch(r"Area of a rectangle (\d+) cm by (\d+) cm \(sq cm\)\?", prompt):
        return Fraction(int(m[1]) * int(m[2]))
    if m := re.fullmatch(r"(\d+)% of (\d+) = \?", prompt):
        return Fraction(int(m[1]) * int(m[2]), 100)
    if m := re.fullmatch(r"(\d+) to the power (\d+) = \?", prompt):
        return Fraction(int(m[1]) ** int(m[2]))
    if m := re.fullmatch(r"x \+ (\d+) = (\d+)\. x = \?", prompt):
        return Fraction(int(m[2]) - int(m[1]))
    sum_ = prompt.removesuffix(" = ?").replace("−", "-").replace("×", "*")
    sum_ = re.sub(r"(\d+)/(\d+)", r"F(\1,\2)", sum_)  # a written fraction
    sum_ = re.sub(r"(?<!\w)(\d+\.\d+)", r"F('\1')", sum_).replace("÷", "/")
    sum_ = re.sub(r"(?<![\w'.(,])(\d+)(?![\w'.,)])|(?<=\()(\d+)(?=\))", lambda m: f"F({m[1] or m[2]})", sum_)
    return eval(sum_, {"F": Fraction})  # only our own generated text reaches this


class LibraryTest(unittest.TestCase):
    def test_every_maths_answer_is_right_and_only_once(self):
        for item in DATA["items"]:
            if item["skill"].startswith("x_"):
                expected, texts = work_out(item["prompt"]["en"]), [o["text"] for o in item["options"]]
                self.assertEqual(Fraction(right(item).replace("−", "-")), expected, item)
                self.assertEqual(sum(Fraction(t) == expected for t in texts), 1, item)

    def test_shape_and_hints(self):
        ids = {s["id"] for s in DATA["skills"]}
        for skill in DATA["skills"]:
            self.assertGreaterEqual(sum(i["skill"] == skill["id"] for i in DATA["items"]), 4, skill["id"])
            self.assertTrue(set(skill["prerequisites"]) <= ids)
        for item in DATA["items"]:
            self.assertEqual(len({o["text"] for o in item["options"]}), 4, item)
            self.assertFalse(states(DATA["hints"][item["skill"]], right(item)), (item["id"], right(item)))
        for m in DATA["misconceptions"]:
            offered = [i for i in DATA["items"] if any(o["misconception"] == m["id"] for o in i["options"])]
            self.assertGreaterEqual(len(offered), 3, m["id"])


if __name__ == "__main__":
    unittest.main()
