"""The benchmark must run, be labelled synthetic, be repeatable, and keep the diagnosis honest.

The limits below are loose on purpose. They catch a rule that breaks, not a change of a few points."""
import contextlib
import io
import unittest

from padhai import benchmark
from tests.helpers import PACK


class Benchmark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.counts = benchmark.run("plain", benchmark.SEEDS["tuning"], 120, PACK)

    def percent(self, questions, part, whole=None):
        count = self.counts[questions]
        return 100 * count[part] / count[whole or (part[0], "children")]

    def test_guessers_rarely_get_a_diagnosis(self):
        for questions in (12, 20):
            self.assertLess(self.percent(questions, ("guesser", "strong")), 15)
            self.assertLess(self.percent(questions, ("guesser", "misconception")), 10)
            self.assertGreater(self.percent(questions, ("guesser", "guessing")), 80)

    def test_strong_evidence_is_usually_right(self):
        self.assertGreater(self.percent(15, ("gap", "strong right"), ("gap", "strong")), 80)
        self.assertGreater(self.percent(15, ("gap", "root right")), 50)
        self.assertGreater(self.percent(20, ("habit", "misconception right"), ("habit", "misconception")), 95)

    def test_strong_children_are_left_alone(self):
        self.assertLess(self.percent(15, ("strong", "root named")), 15)

    def test_careless_children_rarely_get_strong_evidence(self):
        for questions in (15, 30):
            self.assertLess(self.percent(questions, ("slips", "strong")), 10)

    def test_an_on_track_child_has_no_gap_in_untaught_work(self):
        for questions in (15, 30):
            self.assertLess(self.percent(questions, ("on track, marked", "root named")), 10)
            self.assertEqual(self.percent(questions, ("on track, marked", "strong")), 0)

    def test_our_order_beats_a_fixed_order(self):
        fixed = self.percent(15, ("gap, fixed order", "root right"))
        self.assertGreater(self.percent(15, ("gap", "root right")), fixed + 15)

    def test_every_misconception_can_be_found(self):
        """A child who always shows it and knows everything else, Classes 3 to 5, within 30 questions."""
        import random
        for misconception in PACK.misconceptions:
            for grade in (3, 4, 5):
                subject = benchmark._subject(misconception, PACK)
                child = benchmark.habit(misconception, 1.0, benchmark.knows(0))
                history = benchmark.play(child, subject, grade, PACK, random.Random(1))
                named = {benchmark.diagnose(history[:n], PACK, subject).misconception for n in range(1, 31)}
                # A class that is not taught any question with this trap never meets it.
                met = any(i.skill in PACK.taught(grade) for i in PACK.revealing[misconception])
                self.assertEqual(named - {None}, {misconception} if met else set(), (misconception, grade))

    def test_same_seed_same_numbers_and_a_clear_label(self):
        def output():
            text = io.StringIO()
            with contextlib.redirect_stdout(text):
                benchmark.main(["--children", "16"])
            return text.getvalue()

        first = output()
        self.assertEqual(first, output())
        self.assertIn("SYNTHETIC CHILDREN. Not pilot data", first.splitlines()[0])
        self.assertIn("held-out", first)
