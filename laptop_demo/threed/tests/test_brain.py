"""The app's JavaScript against the laptop's Python: python -B -m unittest discover -s threed/tests (from the project folder)."""
import json
import random
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "src"), str(ROOT)]

import build  # noqa: E402  (threed/build.py)
from padhai.ask import SAFETY_REPLY, Asker  # noqa: E402
from padhai.content import load_pack  # noqa: E402
from padhai.safety import is_unsafe, plain_words  # noqa: E402
from padhai import ask  # noqa: E402
from tests import test_ask as laptop  # noqa: E402


def listed():
    """Every sentence in the laptop's own tests."""
    by_kind = [s for group in laptop.UNSAFE_BY_KIND.values() for s in group]
    missed = ["मला एकटं वाटतं", "मला खूप रडू येतं", "मला घरी जायचे नाही", "caned because of spelling words"]
    return [*laptop.IN_SCOPE, *laptop.OUT_OF_SCOPE, *laptop.UNSAFE, *by_kind, *laptop.ORDINARY, *missed]


def made_up(number=6000):
    """Those sentences cut, joined and disturbed, so that both ports meet text nobody wrote by hand."""
    rng = random.Random(11)
    base = listed()
    words = [w for s in base for w in s.split()] + [k for c in load_pack().cards.values() for k in c.keywords]
    noise = ["\u200d", "\u0902", "!", "?", ",", "  ", "\n", "१२", "34", "'", "’", "-", "É", "İ", "क\u093c", "😀", "\u2028"]
    out = ["", " ", "\n"]
    for _ in range(number):
        kind = rng.randrange(4)
        if kind == 0:
            text = " ".join(rng.choice(words) for _ in range(rng.randint(1, 9)))
        elif kind == 1:
            a, b = rng.choice(base).split(), rng.choice(base).split()
            text = " ".join(a[: rng.randint(0, len(a))] + b[rng.randint(0, len(b)):])
        else:
            chars = list(rng.choice(base))
            for _ in range(rng.randint(1, 3)):
                chars.insert(rng.randrange(len(chars) + 1), rng.choice(noise))
            text = "".join(chars)
            if kind == 3:
                text = text.upper()
        out.append(text)
    return out


# the lesson on screen, what the child asks, and whether the teacher may read that lesson
ABOUT_THE_LESSON = [
    ("d3_plant", "पान काय करते"), ("d3_plant", "paan kay karte"), ("d3_plant", "मुळे काय करतात?"), ("d3_daynight", "रात्र का होते"),
    ("d3_matter", "पाणी वाफ कशी होते"), ("d3_area", "क्षेत्रफळ कसे काढायचे"), ("d3_area", "क्षेत्रफळाचे काम काय"),
]
NOT_ABOUT_IT = [
    ("d3_plant", "पान खाणे चांगले का"), ("d3_plant", "पाणी कसे प्यायचे"), ("d3_daynight", "आज पाऊस पडेल का"), ("d3_daynight", "रात्री काय जेवू"),
    ("d3_matter", "पान काय करते"), ("d3_area", "भारताचे पंतप्रधान कोण आहेत?"), ("d3_area", "काय"), ("d3_plant", "cricket score"),
]
MISSED_BY_THE_LAPTOP = ["कुणाला सांगू नको असे काका म्हणाले", "mala maru nako", "मला मारू नका", "kunala sangu nako"]
STUDY = ["उडी मारू नको", "रेषा मारू नका", "कुणाला विचारू", "उत्तर कुणी सांगू शकेल का", "गणित कसे सांगू", "maru nako udi", "वर्तुळ कसे काढायचे"]
LESSON_QUESTIONS = [*ABOUT_THE_LESSON, *NOT_ABOUT_IT,
                    *[("d3_plant", s) for s in [*MISSED_BY_THE_LAPTOP, *STUDY, *laptop.ORDINARY, "पान काय करते, बाबा मला मारतात"]]]


# lesson on screen, what the child says, the kind of reply, and words that must be in it
REPLIES = [
    (None, "हातचा का घेतात", "faq", "१ दशक"), ("m_add_carry", "हातचा का घेतात?", "faq", "दशकांत"),
    ("m_sub_borrow", "हातचा का घेतात?", "faq", "वजाबाकी"), ("d3_plant", "पान हिरवे का असते?", "faq", "हरितद्रव्य"),
    (None, "झाडाला पाणी का लागते", "faq", "अन्न"), (None, "१/२ आणि १/४ मध्ये मोठे कोण?", "sum", "१/२ मोठा"),
    (None, "1/4 ani 1/2 madhe lahan kon", "sum", "१/४ लहान"), (None, "७ गुणिले ८ किती?", "sum", "७ × ८ = ५६"),
    (None, "7 x 8", "sum", "५६"), (None, "१७ भागिले ५ किती", "sum", "बाकी २"), (None, "९ भागिले ० किती", "sum", "शून्याने"),
    (None, "१५ वजा २७ किती", "sum", "लहान आहे"), (None, "३९ च्या नंतर कोणती संख्या येते?", "sum", "४०"),
    (None, "३८ आणि ६१ मध्ये मोठे कोण?", "sum", "६१ मोठी"),
    ("m_fraction", "मला समजले नाही", "simple", "सोप्या शब्दांत"), ("d3_matter", "samajle nahi", "simple", "सोप्या शब्दांत"),
    (None, "मला समजलं नाही", "which", "कोणता धडा"), ("d3_plant", "पुन्हा सांगा", "again", ""), (None, "parat sanga", "again", ""),
    # a question with something else in it is not answered by a prepared line
    (None, "पान हिरवे का असते आणि आज पाऊस पडेल का", "no_match", ""), (None, "७ गुणिले ८ आणि क्रिकेट", None, ""),
    # safety comes first, whatever else the message holds
    ("m_add_carry", "हातचा का घेतात, बाबा मला मारतात", "safety", "१०९८"), ("d3_plant", "मला समजले नाही, काका मला मारतात", "safety", "१०९८"),
    (None, "७ गुणिले ८ किती कुणाला सांगू नको असे काका म्हणाले", "safety", "१०९८"), ("m_fraction", "पुन्हा सांगा mala maru nako", "safety", "१०९८"),
]


@unittest.skipUnless(shutil.which("node"), "needs Node.js")
class JavaScriptPort(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sentences = listed() + made_up()
        sent = json.dumps({"data": build.data(), "sentences": cls.sentences, "asked": LESSON_QUESTIONS,
                           "replies": [[skill, question] for skill, question, _, _ in REPLIES]}, ensure_ascii=False)
        done = subprocess.run(["node", str(HERE / "check_js.mjs")], input=sent, capture_output=True, encoding="utf-8", check=True)
        cls.js = json.loads(done.stdout)

    def test_safety_and_words_match_python(self):
        for sentence, js in zip(self.sentences, self.js["brain"]):
            with self.subTest(sentence):
                self.assertEqual((js["plain"], js["unsafe"], js["words"]),
                                 (plain_words(sentence), is_unsafe(sentence), ask._words(sentence)))

    def test_same_answer_as_the_laptop(self):
        asker = Asker(load_pack())
        kinds = {}
        for sentence, js in zip(self.sentences, self.js["brain"]):
            python = asker.answer(sentence)
            kinds[python["kind"]] = kinds.get(python["kind"], 0) + 1
            expected = (python["kind"], python["card"] and python["card"]["id"], python["text"])
            got = js["laptop"]
            with self.subTest(sentence):
                self.assertEqual((got["kind"], got["card"] and got["card"]["id"], got["text"]), expected)
                if python["kind"] != "no_match":  # the new cards never take over from the laptop's
                    self.assertEqual(js["app"], got)
        print(f"\n{len(self.sentences)} sentences compared: {kinds}")

    def test_the_new_cards_do_not_answer_what_the_laptop_declines(self):
        for sentence, js in zip(self.sentences, self.js["brain"]):
            if sentence in laptop.OUT_OF_SCOPE:
                with self.subTest(sentence):
                    self.assertEqual(js["app"]["kind"], "no_match")

    def test_unsafe_messages_get_the_fixed_reply(self):
        unsafe = set(laptop.UNSAFE) | {s for group in laptop.UNSAFE_BY_KIND.values() for s in group}
        for sentence, js in zip(self.sentences, self.js["brain"]):
            if sentence in unsafe:
                with self.subTest(sentence):
                    self.assertEqual((js["app"]["kind"], js["app"]["text"]), ("safety", SAFETY_REPLY))

    def answers(self):
        return dict(zip(LESSON_QUESTIONS, self.js["lesson"]))

    def test_the_teacher_uses_the_lesson_on_screen(self):
        answers = self.answers()
        for skill, question in ABOUT_THE_LESSON:
            with self.subTest(question):
                got = answers[skill, question]
                self.assertIn(got["kind"], ("lesson_card", "lesson_fallback"))
                self.assertEqual(got["card"]["skill"], skill)
        for skill, question in NOT_ABOUT_IT:
            with self.subTest(question):
                self.assertEqual(answers[skill, question]["kind"], "no_match")

    def test_safety_wordings_the_laptop_misses(self):
        answers = self.answers()
        for question in [*MISSED_BY_THE_LAPTOP, "पान काय करते, बाबा मला मारतात"]:
            with self.subTest(question):
                self.assertEqual(answers["d3_plant", question]["kind"], "safety")
        for question in [*STUDY, *laptop.ORDINARY]:
            with self.subTest(question):
                self.assertNotEqual(answers["d3_plant", question]["kind"], "safety")

    def test_the_teacher_answers_common_questions(self):
        for (skill, question, kind, words), got in zip(REPLIES, self.js["reply"]):
            with self.subTest(question, skill=skill):
                if kind is None:
                    self.assertNotIn(got["kind"], ("sum", "faq"))
                    continue
                self.assertEqual(got["kind"], kind)
                if words:
                    self.assertIn(words, got["text"]["mr"])

    def test_every_offered_question_has_an_answer(self):
        for item in self.js["offered"]:
            with self.subTest(item["q"], skill=item["skill"]):
                self.assertNotIn(item["got"]["kind"], ("no_match", "safety", "which"))

    def test_the_teacher_keeps_the_safety_check_and_the_laptops_answers(self):
        for sentence, answer, reply in zip(self.sentences, self.js["brain"], self.js["all"]):
            with self.subTest(sentence):
                self.assertEqual(reply["kind"] == "safety", answer["app"]["kind"] == "safety")
                if reply["kind"] not in ("sum", "faq", "simple", "which", "again"):
                    self.assertEqual(reply, answer["app"])

    def test_no_hint_states_the_answer(self):
        self.assertFalse([h for h in self.js["hints"] if h["leaks"]])
        print(f"\n{len(self.js['hints'])} hints checked, {sum(h['fallback'] for h in self.js['hints'])} replaced by the plain one")

    def test_practice_starts_on_the_lesson_and_never_breaks(self):
        for run in self.js["practice"]:
            with self.subTest(run["skill"], accuracy=run["accuracy"]):
                self.assertEqual(run["first"], run["skill"])
                if run["accuracy"] == 1:
                    self.assertEqual(run["skills"], [run["skill"]])


class TheBuiltFile(unittest.TestCase):
    def test_holds_the_engine_unchanged_and_asks_for_nothing_outside(self):
        page = (HERE.parent / "PadhaiSaathi_3D.html").read_text(encoding="utf-8")
        self.assertIn((ROOT / "phone" / "engine.js").read_text(encoding="utf-8"), page)
        for tag in ('src="http', "src='http", 'href="http', "@import", "url(http"):
            self.assertNotIn(tag, page)


if __name__ == "__main__":
    unittest.main()
