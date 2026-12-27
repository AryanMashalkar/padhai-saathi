import copy
import json
import re
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from padhai.content import CONTENT_DIR, FILES, PackError, ancestors, build_pack, load_pack
from padhai.expressions import evaluate, printed_sum, read_number

RAW = {name: json.loads((CONTENT_DIR / f"{name}.json").read_text(encoding="utf-8")) for name in FILES}


class ShippedPack(unittest.TestCase):
    def setUp(self):
        self.pack = load_pack()

    def test_size_and_honest_status(self):
        subjects = [s.subject for s in self.pack.skills.values()]
        self.assertEqual((subjects.count("maths"), subjects.count("reading")), (12, 4))
        self.assertEqual(self.pack.info.review_status, "draft - needs teacher review")
        for skill in self.pack.skills:
            self.assertGreaterEqual(len(self.pack.items_for(skill)), 4, skill)

    def test_no_claim_of_official_approval(self):
        text = json.dumps(RAW, ensure_ascii=False).upper()
        for body in ("NCERT", "SCERT", "BALBHARATI", "बालभारती"):
            self.assertNotIn(body, text)

    def test_prerequisites_come_first_in_learning_order(self):
        for skill in self.pack.skills.values():
            for before in skill.prerequisites:
                self.assertLess(self.pack.order[before], self.pack.order[skill.id])

    def test_the_right_answer_is_not_always_in_the_same_place(self):
        answers = [i.answer for i in self.pack.items.values()]
        for letter in "abcd":
            self.assertGreater(answers.count(letter), len(answers) * 0.15)

    def test_every_misconception_is_used(self):
        items = [*self.pack.items.values(), *(i for f in self.pack.forms.values() for i in f.items)]
        used = {o.misconception for i in items for o in i.options if o.misconception}
        self.assertEqual(used, set(self.pack.misconceptions))

    def test_vowel_sign_mistakes_differ_only_in_vowel_signs(self):
        consonants = lambda text: re.sub("[\u093e-\u094c\u0902]", "", text)  # noqa: E731
        in_forms = [i for f in self.pack.forms.values() for i in f.items if i.skill == "r_words"]
        for item in [*self.pack.items_for("r_words"), *in_forms]:
            for option in item.options:
                if option.misconception:
                    self.assertEqual(consonants(option.text), consonants(item.option(item.answer).text), item.id)

    def test_a_tagged_wrong_answer_has_one_cause(self):
        """No tagged option in a 'which is largest' or 'how many full boxes' question fits a second mistake."""
        value = lambda o: int(read_number(o.text))  # noqa: E731
        for item in self.pack.items_for("m_compare"):
            best, worst = (min, max) if "smallest" in item.prompt.en else (max, min)
            longest = max(len(str(value(o))) for o in item.options)
            fits = {
                "big_small_mixed": worst(item.options, key=value),
                "compares_ones": best(item.options, key=lambda o: value(o) % 10),
                "compares_first_digit": best(item.options, key=lambda o: str(value(o))) if longest > 2 else None,
            }
            for option in (o for o in item.options if o.misconception):
                self.assertEqual([m for m, o in fits.items() if o == option], [option.misconception], item.id)
        for item in self.pack.items_for("m_division"):
            if "//" in item.expression:
                whole, part = map(int, item.expression.split("//"))
                self.assertNotIn(whole % part, (whole // part - 1, whole // part, whole // part + 1), item.id)
        tags = {o.text: o.misconception for o in self.pack.items["m_place_value_p6"].options}
        self.assertEqual(tags, {"५०": None, "५": "face_value", "५७": None, "५००": None})

    def test_questions_that_were_replaced_do_not_come_back_under_the_old_id(self):
        gone = {"m_place_value_p4", "m_compare_p5", "m_compare_p6", "m_division_p4"}
        self.assertFalse(gone & set(self.pack.items))

    def test_the_pilot_forms_cover_every_skill_once(self):
        for form in self.pack.forms.values():
            self.assertEqual(sorted(i.skill for i in form.items), sorted(self.pack.skills))

    def test_what_a_class_should_know(self):
        self.assertEqual(self.pack.taught(5), set(self.pack.skills))
        self.assertEqual({self.pack.skills[s].grade for s in self.pack.taught(3)}, {1, 2, 3})
        self.assertEqual(self.pack.taught(4) - self.pack.taught(4, ["m_division"]), {"m_division", "m_fraction"})

    def test_ancestors(self):
        graph = {"a": (), "b": ("a",), "c": ("b",)}
        self.assertEqual(ancestors("c", graph), {"a", "b"})


class BadPacks(unittest.TestCase):
    def setUp(self):
        self.raw = copy.deepcopy(RAW)
        self.item = self.raw["items"][0]
        self.sum = next(i for i in self.raw["items"] if i["id"] == "m_add_carry_p1")

    def refused(self, expected: str):
        with self.assertRaises(PackError) as caught:
            build_pack(self.raw)
        self.assertIn(expected, str(caught.exception))

    def test_cycle(self):
        self.raw["skills"][0]["prerequisites"] = ["m_word_problem"]
        self.refused("cycle")

    def test_unknown_prerequisite(self):
        self.raw["skills"][0]["prerequisites"] = ["nothing"]
        self.refused("unknown prerequisite")

    def test_prerequisite_from_a_higher_class(self):
        next(s for s in self.raw["skills"] if s["id"] == "m_place_value")["grade"] = 5
        self.refused("belongs to a higher class")

    def test_duplicate_id(self):
        self.raw["items"][1]["id"] = self.item["id"]
        self.refused("more than once")

    def test_wrong_answer_marked(self):
        self.sum["answer"] = next(o["id"] for o in self.sum["options"] if o["id"] != self.sum["answer"])
        self.refused("marked answer is not 85")

    def test_wrong_expression(self):
        self.sum["expression"] = "47 + 39"
        self.refused("marked answer is not 86")

    def test_question_and_expression_disagree(self):
        self.sum["prompt"]["mr"] = "४७ + ३९ = ?"
        self.refused("printed sum")

    def test_missing_expression(self):
        del self.sum["expression"]
        self.refused("needs an expression")

    def test_dangerous_expression(self):
        self.sum["expression"] = "__import__('os').getcwd()"
        self.refused("not allowed")

    def test_mistake_that_does_not_give_the_shown_number(self):
        next(o for o in self.sum["options"] if o.get("misconception") == "forgets_carry")["expression"] = "47 + 38"
        self.refused("the mistake gives 85")

    def test_unknown_misconception(self):
        next(o for o in self.sum["options"] if "misconception" in o)["misconception"] = "nothing"
        self.refused("unknown misconception")

    def test_misconception_from_an_unrelated_skill(self):
        next(o for o in self.sum["options"] if "misconception" in o)["misconception"] = "part_to_part"
        self.refused("does not lead to m_add_carry")

    def test_right_answer_tagged_as_a_mistake(self):
        right = next(o for o in self.sum["options"] if o["id"] == self.sum["answer"])
        right |= {"misconception": "forgets_carry", "expression": "47 + 38"}
        self.refused("right answer is tagged")

    def test_same_option_twice(self):
        self.sum["options"][0]["text"] = self.sum["options"][1]["text"]
        self.refused("same")

    def test_misconception_that_too_few_questions_can_reveal(self):
        for item in self.raw["items"]:
            for option in item["options"]:
                if option.get("misconception") == "ekon" and item["id"] != "m_count_100_p1":
                    del option["misconception"]
        self.refused("ekon: only 1 practice items")

    def move_answer(self, item: dict, letter: str):
        texts = {o["id"]: {k: v for k, v in o.items() if k != "id"} for o in item["options"]}
        texts[item["answer"]], texts[letter] = texts[letter], texts[item["answer"]]
        item["options"] = [{"id": i} | texts[i] for i in "abcd"]
        item["answer"] = letter

    def test_right_answers_always_in_one_place(self):
        for item in self.raw["items"]:
            if item["skill"] == "m_word_problem":
                self.move_answer(item, "a")
        self.refused("m_word_problem: the right answers are not spread evenly")

    def test_forms_with_answers_in_different_or_uneven_places(self):
        item = self.raw["forms"][1]["items"][0]
        self.move_answer(item, "d" if item["answer"] != "d" else "a")
        self.refused("right answers in the same places")
        for form in self.raw["forms"]:
            for item in form["items"]:
                self.move_answer(item, "d")
        self.refused("forms: the right answers are not spread evenly")

    def test_too_few_items(self):
        self.raw["items"] = [i for i in self.raw["items"] if i["skill"] != "m_compare" or i["id"].endswith("1")]
        self.refused("has 1 items")

    def test_missing_card(self):
        self.raw["lessons"].pop()
        self.refused("lesson card")

    def test_missing_marathi(self):
        self.item["prompt"]["mr"] = "English only"
        self.refused("Marathi text is missing")

    def test_missing_gloss(self):
        next(i for i in self.raw["items"] if i["skill"] == "r_words")["options"][0].pop("text_en")
        self.refused("English gloss is missing")

    def test_claimed_approval(self):
        self.raw["pack"]["review_status"] = "NCERT approved"
        self.refused("review_status")

    def test_forms_that_test_different_skills(self):
        self.raw["forms"][0]["items"].pop()
        self.refused("same skills")

    def test_unexpected_field_and_missing_file(self):
        self.item["note"] = "x"
        self.refused("note")
        with tempfile.TemporaryDirectory() as folder, self.assertRaises(PackError):
            load_pack(Path(folder))


class Expressions(unittest.TestCase):
    def test_exact_values(self):
        self.assertEqual(evaluate("2/7 + 3/7"), Fraction(5, 7))
        self.assertEqual(evaluate("max(1/2, 1/3)"), Fraction(1, 2))
        self.assertEqual(evaluate("17 // 5 + 17 % 5"), 5)

    def test_refused(self):
        for bad in ("2 ** 9", "1 / 0", "x", "1.5", "True", "max(1)", "abs(1)", "1 +", "'a' * 9", "1+" * 60 + "1"):
            with self.subTest(bad), self.assertRaises(ValueError):
                evaluate(bad)

    def test_marathi_digits(self):
        self.assertEqual(read_number("८५"), 85)
        self.assertEqual(read_number("३/४"), Fraction(3, 4))
        self.assertEqual(printed_sum("६ × ५ = ?"), 30)
        self.assertIsNone(printed_sum("८ चा अर्धा भाग किती?"))
        for bad in ("", "85 लाडू", "1/0"):
            with self.subTest(bad), self.assertRaises(ValueError):
                read_number(bad)
