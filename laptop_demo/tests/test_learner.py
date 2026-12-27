import itertools
import unittest

from padhai.diagnosis import diagnose
from padhai.learner import Attempt, BktParameters, in_order, replay, update
from padhai.next_item import choose_next
from tests.helpers import PACK, event_id, history

NO_REGROUP = [
    ("m_add_carry_p1", "no_regroup"),
    ("m_add_carry_p2", "no_regroup"),
    ("m_place_value_p1", "no_regroup"),
    ("m_place_value_p3", "no_regroup"),
]
COUNTS_WELL = [("m_count_100_p1", "right"), ("m_count_100_p2", "right")]


def untagged_mistake(item_id: str) -> list[Attempt]:
    item = PACK.items[item_id]
    option = next(o for o in item.options if o.id != item.answer and not o.misconception)
    return [Attempt(event_id(1), item_id, item.skill, False, option.misconception, "2026-12-25T06:00:00.000000Z")]


class LearnerModel(unittest.TestCase):
    def test_one_step_by_hand(self):
        p = BktParameters(known_at_start=0.5, learn=0.1, slip=0.1, guess=0.2)
        # right: 0.45 / (0.45 + 0.10) = 0.8182, then + 0.1 * 0.1818
        self.assertAlmostEqual(update(0.5, True, p), 0.83636, places=5)
        # wrong: 0.05 / (0.05 + 0.40) = 0.1111, then + 0.1 * 0.8889
        self.assertAlmostEqual(update(0.5, False, p), 0.2, places=5)

    def test_right_raises_and_wrong_lowers(self):
        for start in (0.1, 0.4, 0.7):
            self.assertGreater(update(start, True), start)
            self.assertLess(update(start, False), max(start, 0.23))

    def test_status(self):
        def status(*choices):
            answers = [(f"m_add_carry_p{1 + n % 5}", c) for n, c in enumerate(choices)]
            return replay(history(*answers))["m_add_carry"].status

        self.assertEqual(status("no_regroup"), "unchecked")
        self.assertEqual(status("no_regroup", "no_regroup"), "weak")
        self.assertEqual(status("right", "no_regroup"), "developing")
        self.assertEqual(status("right", "right"), "secure")
        # Two lucky guesses after two mistakes do not make a skill secure.
        self.assertEqual(status("no_regroup", "no_regroup", "right", "right"), "weak")
        # Two right out of three is not secure yet, and three out of four is.
        self.assertEqual(status("no_regroup", "right", "right"), "developing")
        self.assertEqual(status("no_regroup", "right", "right", "right"), "secure")
        # Only the latest six count: a child who has learned it is not weak for ever.
        self.assertEqual(status(*["no_regroup"] * 4, *["right"] * 5), "secure")

    def test_every_order_gives_the_same_result(self):
        events = history(*NO_REGROUP, ("m_add_carry_p3", "right"))
        states, found, following = replay(events), diagnose(events, PACK), choose_next(events, PACK, 4)
        for order in itertools.permutations(events):
            self.assertEqual(replay(order), states)
            self.assertEqual(diagnose(order, PACK), found)
            self.assertEqual(choose_next(order, PACK, 4), following)

    def test_same_time_is_ordered_by_event_id(self):
        first, second = history(("m_add_carry_p1", "right"), ("m_add_carry_p2", "no_regroup"))
        second = type(second)(**(vars(second) | {"occurred_at": first.occurred_at}))
        self.assertEqual(in_order([second, first]), in_order([first, second]))


    def test_a_tablets_own_numbering_beats_its_clock(self):
        def attempt(name, device, sequence, minute):
            return Attempt(name, "m_add_carry_p1", "m_add_carry", True, None, f"2026-12-25T06:{minute:02}:00.000000Z",
                           device, sequence)

        # Tablet A's clock was put back between its first and second answer. B's answer came after both.
        events = [attempt("a1", "A", 1, 30), attempt("a2", "A", 2, 10), attempt("b1", "B", 1, 40),
                  attempt("b2", "B", 2, 41), attempt("old", "A", 0, 5)]
        for order in itertools.permutations(events):
            self.assertEqual([a.event_id for a in in_order(order)], ["old", "a1", "a2", "b1", "b2"])


class DiagnosisRules(unittest.TestCase):
    def test_nothing_or_one_answer_is_not_enough(self):
        for answers in ([], NO_REGROUP[:1], [("m_add_carry_p1", "right")]):
            found = diagnose(history(*answers), PACK)
            self.assertEqual(found.status, "not_enough_evidence")
            self.assertEqual((found.root_skill, found.evidence), (None, ()))

    def test_no_gap(self):
        self.assertEqual(diagnose(history(*COUNTS_WELL), PACK).status, "no_gap_found")

    def test_likely_until_the_step_before_is_checked(self):
        found = diagnose(history(*NO_REGROUP[:2]), PACK)
        self.assertEqual((found.status, found.root_skill), ("likely", "m_add_carry"))
        # Two sightings are enough to look into it, not enough to name it.
        self.assertEqual((found.misconception, found.check_next), (None, "m_place_value"))

    def test_walks_back_to_the_root_and_cites_the_evidence(self):
        events = history(*NO_REGROUP, *COUNTS_WELL)
        found = diagnose(events, PACK)
        self.assertEqual((found.status, found.check_next, found.misconception), ("strong_evidence", None, "no_regroup"))
        self.assertEqual((found.focus_skill, found.root_skill), ("m_add_carry", "m_place_value"))
        self.assertEqual(found.evidence, tuple(e.event_id for e in events))
        self.assertIn("Addition with carrying", found.explanation["en"])
        self.assertIn("दशक आणि एकक", found.explanation["mr"])

    def test_unrelated_answers_are_not_cited(self):
        events = history(("m_compare_p1", "right"), *NO_REGROUP, *COUNTS_WELL)
        self.assertNotIn(events[0].event_id, diagnose(events, PACK).evidence)

    def test_stops_at_a_secure_step(self):
        fine = [("m_place_value_p1", "right"), ("m_place_value_p3", "right"),
                ("m_add_no_carry_p1", "right"), ("m_add_no_carry_p2", "right")]
        found = diagnose(history(*NO_REGROUP[:2], *fine), PACK)
        self.assertEqual((found.status, found.root_skill, found.check_next), ("likely", "m_add_carry", "m_add_carry"))
        found = diagnose(history(*NO_REGROUP[:2], *fine, ("m_add_carry_p3", "no_regroup")), PACK)
        self.assertEqual((found.status, found.root_skill), ("strong_evidence", "m_add_carry"))
        self.assertIn("'Tens and ones': 2 of 2 right", found.explanation["en"])

    def test_same_question_twice_is_not_a_pattern(self):
        found = diagnose(history(NO_REGROUP[0], NO_REGROUP[0]), PACK)
        self.assertIsNone(found.misconception)

    def test_a_pattern_across_skills_counts_before_any_skill_is_weak(self):
        found = diagnose(history(("m_add_carry_p1", "no_regroup"), ("m_mul_2digit_p1", "no_regroup")), PACK)
        self.assertEqual((found.status, found.misconception), ("likely", None))
        self.assertEqual(found.check_next, "m_place_value")

    def test_easy_right_answers_do_not_hide_an_open_misconception(self):
        easy = [("m_place_value_p2", "right"), ("m_place_value_p6", "right"), ("m_place_value_p5", "right")]
        events = [*NO_REGROUP, *COUNTS_WELL, *easy]
        self.assertEqual(diagnose(history(*events), PACK).root_skill, "m_place_value")
        cleared = [*events, ("m_place_value_p1", "right")]
        self.assertNotEqual(diagnose(history(*cleared), PACK).root_skill, "m_place_value")

    def test_a_word_problem_can_fail_because_of_reading(self):
        found = diagnose(history(
            ("m_word_problem_p1", "wrong_operation"), ("m_word_problem_p2", "wrong_operation"),
            ("r_sentence_p1", "copies_a_word"), ("r_sentence_p2", "copies_a_word"),
            ("r_words_p1", "right"), ("r_words_p2", "right"), ("r_sentence_p3", "copies_a_word"),
        ), PACK, "maths")
        self.assertEqual((found.focus_skill, found.root_skill), ("m_word_problem", "r_sentence"))
        self.assertEqual((found.status, found.misconception), ("strong_evidence", "copies_a_word"))

    def test_a_step_with_one_right_and_one_wrong_is_not_cleared(self):
        mixed = [("m_place_value_p1", "no_regroup"), ("m_place_value_p3", "right"),
                 ("m_add_no_carry_p1", "right"), ("m_add_no_carry_p2", "wrong_sign")]
        found = diagnose(history(*NO_REGROUP[:2], *mixed), PACK)
        self.assertEqual(found.status, "likely")
        self.assertIn(found.check_next, ("m_place_value", "m_add_no_carry"))

    def test_the_earlier_of_two_linked_failing_skills_is_the_root(self):
        """The step between them is not settled, so it must not hide the earlier one."""
        found = diagnose(history(
            ("m_add_carry_p1", "forgets_carry"), ("m_add_carry_p2", "face_value"),
            ("m_add_no_carry_p1", "right"), ("m_add_no_carry_p2", "wrong_sign"),
            ("m_place_value_p1", "face_value"), ("m_place_value_p2", "digits_swapped"),
        ), PACK)
        self.assertEqual((found.focus_skill, found.root_skill), ("m_add_carry", "m_place_value"))

    def test_a_misconception_needs_most_of_its_chances(self):
        three = [("m_add_carry_p1", "no_regroup"), ("m_add_carry_p2", "no_regroup"), ("m_add_carry_p3", "no_regroup")]
        self.assertEqual(diagnose(history(*three), PACK).misconception, "no_regroup")
        other = [("m_add_carry_p4", "forgets_carry"), ("m_add_carry_p5", "forgets_carry"),
                 ("m_place_value_p1", "face_value")]
        self.assertIsNone(diagnose(history(*three, *other), PACK).misconception)  # 3 of 6 chances

    def test_a_reading_root_is_not_explained_by_a_subtraction_mistake(self):
        found = diagnose(history(
            ("m_sub_borrow_p1", "small_from_large"), ("m_sub_borrow_p2", "small_from_large"),
            ("r_sentence_p1", "copies_a_word"), ("r_sentence_p2", "copies_a_word"),
            ("m_word_problem_p1", "small_from_large"), ("m_word_problem_p3", "small_from_large"),
            ("m_place_value_p1", "right"), ("m_place_value_p2", "right"),
            ("r_words_p1", "right"), ("r_words_p2", "right"),
        ), PACK)
        self.assertEqual((found.root_skill, found.misconception), ("m_sub_borrow", "small_from_large"))
        self.assertEqual([(o.root_skill, o.misconception) for o in found.other_roots], [("r_sentence", None)])
        self.assertIn("A separate weak step: 'Reading a sentence'", found.explanation["en"])

    def test_near_random_answers_are_called_guessing_and_no_cause_is_named(self):
        answers = [
            ("m_add_carry_p1", "face_value"), ("m_sub_borrow_p1", "forgets_reduce"), ("m_mul_groups_p1", "right"),
            ("m_division_p1", "divide_as_times"), ("m_mul_2digit_p1", "no_regroup"), ("m_fraction_p1", "part_to_part"),
            ("m_word_problem_p1", "wrong_operation"), ("m_compare_p1", "right"),
        ]
        # After 8 answers a deep gap can look the same, so ask easy questions before saying it.
        early = diagnose(history(*answers), PACK)
        self.assertEqual((early.status, early.root_skill, early.check_next), ("not_enough_evidence", None, "m_count_100"))
        following = choose_next(history(*answers), PACK, 4)
        self.assertEqual((following.item.skill, following.reason), ("m_count_100", "easy_start"))
        answers += [("m_count_100_p1", "ekon"), ("m_count_100_p2", "right"), ("m_count_100_p3", "before_after"),
                    ("m_sub_borrow_p2", "small_from_large")]
        found = diagnose(history(*answers), PACK)
        self.assertEqual((found.status, found.root_skill, found.misconception), ("may_be_guessing", None, None))
        following = choose_next(history(*answers), PACK, 4)
        self.assertEqual((following.item.skill, following.reason), ("m_count_100", "easy_start"))

    def test_two_slips_are_not_strong_evidence_and_a_clear_run_of_mistakes_is(self):
        """The step before is secure and no misconception repeats, so only the root's own answers decide."""
        before = [*[(f"m_count_100_p{n}", "right") for n in (1, 2, 3, 4)], ("m_place_value_p1", "face_value"),
                  ("m_place_value_p2", "digits_swapped")]
        self.assertEqual(diagnose(history(*before), PACK).status, "likely")
        third_wrong = [*before, ("m_place_value_p3", "forgets_carry")]
        self.assertEqual(diagnose(history(*third_wrong), PACK).status, "strong_evidence")
        three_of_six = [*third_wrong, *[(f"m_place_value_p{n}", "right") for n in (6, 5, 2)]]
        found = diagnose(history(*three_of_six), PACK)
        self.assertEqual((found.status, found.root_skill, found.check_next), ("likely", "m_place_value", "m_place_value"))

    def test_an_untaught_skill_is_never_a_gap(self):
        mistakes = history(("m_mul_2digit_p1", "no_regroup"), ("m_mul_2digit_p4", "no_regroup"),
                           ("m_mul_2digit_p3", "no_regroup"), ("m_fraction_p1", "part_to_part"),
                           ("m_fraction_p3", "part_to_part"), ("m_fraction_p2", "big_denominator"))
        self.assertIsNotNone(diagnose(mistakes, PACK, "maths", PACK.taught(4)).root_skill)
        for taught in (PACK.taught(3), PACK.taught(4, ["m_mul_2digit", "m_division"])):
            found = diagnose(mistakes, PACK, "maths", taught)
            self.assertEqual((found.status, found.root_skill, found.evidence), ("not_enough_evidence", None, ()))

    def test_subject_filter(self):
        events = history(*NO_REGROUP)
        self.assertEqual(diagnose(events, PACK, "reading").status, "not_enough_evidence")


class NextQuestion(unittest.TestCase):
    def test_checks_the_suspected_step_with_a_question_that_can_reveal_it(self):
        following = choose_next(history(*NO_REGROUP[:2]), PACK, 4)
        self.assertEqual((following.item.skill, following.reason), ("m_place_value", "check_step"))
        self.assertIn("no_regroup", [o.misconception for o in following.item.options])

    def test_practises_a_confirmed_root(self):
        following = choose_next(history(*NO_REGROUP, *COUNTS_WELL), PACK, 4)
        self.assertEqual((following.item.skill, following.reason), ("m_place_value", "practise_root_cause"))

    def test_finishes_checking_a_single_mistake(self):
        following = choose_next(history(NO_REGROUP[0]), PACK, 4)
        self.assertEqual((following.item.skill, following.reason), ("m_add_carry", "same_trap"))
        self.assertIn("no_regroup", [o.misconception for o in following.item.options])

    def test_finishes_checking_an_untagged_mistake(self):
        following = choose_next(untagged_mistake("m_place_value_p6"), PACK, 4)
        self.assertEqual((following.item.skill, following.reason), ("m_place_value", "finish_checking"))

    def test_starts_one_class_below(self):
        self.assertEqual(choose_next([], PACK, 3).item.skill, "m_place_value")
        self.assertEqual(choose_next([], PACK, 4).item.skill, "m_add_carry")
        self.assertEqual(choose_next([], PACK, 4, "reading").item.skill, "r_passage")

    def test_never_asks_above_the_childs_class_or_what_is_not_taught_yet(self):
        for grade, not_yet in ((3, ()), (3, ("m_division",)), (4, ("m_fraction", "m_sub_borrow")), (5, ("r_passage",))):
            taught = PACK.taught(grade, not_yet)
            for subject in ("maths", "reading"):
                for wrong_every in (1, 2, 3, 100):
                    answers = []
                    for n in range(40):
                        item = choose_next(history(*answers), PACK, grade, subject, not_yet).item
                        self.assertIn(item.skill, taught)
                        tags = [o.misconception for o in item.options if o.misconception]
                        answers.append((item.id, "right" if n % wrong_every else tags[n % len(tags)]))

    def test_the_same_trap_is_not_followed_into_an_untaught_skill(self):
        """Every taught question with this trap has been used once; unused ones exist only in untaught skills."""
        seen = history(("m_place_value_p1", "no_regroup"), ("m_place_value_p3", "no_regroup"))
        self.assertEqual(choose_next(seen, PACK, 4).item.skill, "m_add_carry")
        following = choose_next(seen, PACK, 4, not_yet_taught=["m_add_carry"])
        self.assertIn(following.item.skill, PACK.taught(4, ["m_add_carry"]))

    def test_old_answers_above_the_class_do_not_steer_the_questions(self):
        above = history(("m_fraction_p1", "part_to_part"), ("m_fraction_p3", "part_to_part"))
        self.assertEqual(choose_next(above, PACK, 3), choose_next([], PACK, 3))

    def test_never_repeats_the_last_question_over_long_runs(self):
        for choose_wrong in (True, False):
            answers = []
            for _ in range(60):
                item = choose_next(history(*answers), PACK, 4).item
                if answers:
                    self.assertNotEqual(item.id, answers[-1][0])
                tags = [o.misconception for o in item.options if o.misconception]
                answers.append((item.id, tags[0] if choose_wrong else "right"))
