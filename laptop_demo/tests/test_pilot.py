import contextlib
import io
import os
import unittest
from datetime import timedelta
from unittest import mock

from padhai import admin
from padhai.pilot import Score, report
from tests.helpers import PACK, ApiTest


def scores(arm, *pairs):
    """Pairs of (pre, post); None means the child missed that test."""
    return [
        Score(f"{arm}{number}", arm, phase, value)
        for number, pair in enumerate(pairs)
        for phase, value in zip(("pre", "post"), pair)
        if value is not None
    ]


class Statistics(unittest.TestCase):
    def test_worked_example(self):
        # gains 10, 20, 30: mean 20, sd 10, t(2) = 4.303, half width 4.303 * 10 / sqrt(3) = 24.84
        # pre sd 10, post sd 20, average 15, so d_av = 20 / 15 = 1.33
        result = report(scores("programme", (40, 50), (50, 70), (60, 90)))["programme"]
        self.assertEqual((result["mean_pre_percent"], result["mean_post_percent"]), (50, 70))
        self.assertEqual(result["mean_gain_points"], 20)
        self.assertEqual(result["gain_ci95_points"], [-4.84, 44.84])
        self.assertEqual(result["effect_size_d_av"], 1.33)

    def test_only_matched_pairs_count_and_losses_are_reported(self):
        result = report(scores("programme", (40, 50), (50, 70), (0, None), (None, 100)))["programme"]
        self.assertEqual((result["matched_pairs"], result["missing_post"], result["missing_pre"]), (2, 1, 1))
        self.assertEqual(result["mean_gain_points"], 15)

    def test_warns_without_a_comparison_group(self):
        result = report(scores("programme", (40, 50), (50, 70)))
        self.assertIsNone(result["comparison"])
        self.assertIsNone(result["difference_in_gain"])
        self.assertIn("does NOT show", result["warnings"][0])
        self.assertTrue(any("Fewer than 30" in w for w in result["warnings"]))

    def test_one_child_is_not_a_comparison_group(self):
        both = scores("programme", (40, 50), (50, 70)) + scores("comparison", (40, 50))
        self.assertIn("No usable comparison group", report(both)["warnings"][0])

    def test_difference_between_groups(self):
        # gains 10,20,30 and 0,10,20: difference 10, se sqrt(100/3 + 100/3) = 8.165, df 4, t 2.776
        both = scores("programme", (40, 50), (50, 70), (60, 90)) + scores("comparison", (40, 40), (50, 60), (60, 80))
        result = report(both)
        self.assertEqual(result["difference_in_gain"], {"points": 10, "ci95_points": [-12.67, 32.67]})
        self.assertFalse(any("No usable comparison" in w for w in result["warnings"]))

    def test_empty_and_tiny_pilots_give_no_numbers(self):
        for rows, pairs in (([], 0), (scores("programme", (40, 50)), 1)):
            result = report(rows)["programme"]
            self.assertEqual(result["matched_pairs"], pairs)
            self.assertIsNone(result["gain_ci95_points"])
            self.assertIsNone(result["effect_size_d_av"])

    def test_identical_scores_have_no_effect_size(self):
        self.assertIsNone(report(scores("programme", (50, 60), (50, 60)))["programme"]["effect_size_d_av"])

    def test_equal_gains_give_no_interval(self):
        result = report(scores("programme", (10, 30), (20, 40)))
        self.assertEqual(result["programme"]["mean_gain_points"], 20)
        self.assertIsNone(result["programme"]["gain_ci95_points"])
        self.assertTrue(any("no honest interval" in w for w in result["warnings"]))
        both = scores("programme", (10, 30), (20, 40)) + scores("comparison", (10, 20), (20, 30))
        self.assertEqual(report(both)["difference_in_gain"], {"points": 10, "ci95_points": None})

    def test_warns_about_short_gaps_and_shared_classes(self):
        def warnings(post_day):
            return " ".join(report([
                Score("A", None, "pre", 10, "2026-12-01"), Score("A", None, "post", 20, post_day),
                Score("B", None, "pre", 10, "2026-12-01"), Score("B", None, "post", 40, "2027-01-30"),
            ])["warnings"])

        self.assertIn("only 3 day(s) after", warnings("2026-12-04"))
        self.assertNotIn("day(s) after", warnings("2027-01-20"))
        self.assertIn("not independent", warnings("2027-01-20"))

    def test_large_samples_use_the_wider_table_row(self):
        pairs = [(50, 60 if n % 2 else 40) for n in range(100)]  # df 99 uses the row for 60: t = 2.000
        low, high = report(scores("programme", *pairs))["programme"]["gain_ci95_points"]
        self.assertAlmostEqual(high, 2.0 * 10.0504 / 10, places=2)
        self.assertEqual(low, -high)


class Submissions(ApiTest):
    def send(self, code, phase, right: int, status=200, headers=None, **changes):
        items = PACK.forms[phase].items
        answers = {i.id: i.answer if n < right else None for n, i in enumerate(items)}
        body = {"learner_code": code, "phase": phase, "answers": answers} | changes
        reply = self.client.post("/v1/pilot/submissions", headers=headers or self.teacher, json=body)
        self.assertEqual(reply.status_code, status, reply.text)
        return reply.json()

    def test_marked_on_the_server_and_saved_once(self):
        code = self.learner(pilot_arm="programme")
        self.assertEqual(self.send(code, "pre", 8), {"status": "accepted"})
        self.assertEqual(self.send(code, "pre", 8), {"status": "duplicate"})
        self.assertEqual(self.send(code, "pre", 16, status=409)["detail"], "already_submitted")
        self.send(code, "post", 12)
        result = self.get("/v1/pilot/report")["programme"]
        self.assertEqual((result["mean_pre_percent"], result["mean_post_percent"]), (50, 75))

    def test_post_before_pre_is_refused(self):
        code = self.learner()
        self.assertEqual(self.send(code, "post", 6, status=409)["detail"], "pre_form_missing")
        self.assertEqual(self.rows("SELECT * FROM pilot_submissions"), [])

    def test_a_tablet_cannot_submit_a_form(self):
        code = self.learner()
        self.assertEqual(self.send(code, "pre", 8, status=403, headers=self.device)["detail"], "teacher_only")
        self.assertEqual(self.rows("SELECT * FROM pilot_submissions"), [])

    def test_a_pre_form_after_practice_is_refused(self):
        code = self.learner()
        self.sync([self.event(code, 1)])
        self.assertEqual(self.send(code, "pre", 8, status=409)["detail"], "practice_already_started")
        self.assertEqual(self.rows("SELECT * FROM pilot_submissions"), [])

    def test_a_pre_form_stays_a_duplicate_after_practice(self):
        code = self.learner()
        self.send(code, "pre", 8)
        self.now += timedelta(hours=1)
        self.sync([self.event(code, 1, occurred_at=self.now.isoformat())])
        self.assertEqual(self.send(code, "pre", 8), {"status": "duplicate"})
        self.assertFalse(any("already practised" in w for w in self.get("/v1/pilot/report")["warnings"]))

    def test_practice_that_arrives_late_is_flagged_in_the_report(self):
        code = self.learner()
        self.send(code, "pre", 8)
        self.sync([self.event(code, 1)])  # answered five hours earlier, on a tablet that was offline
        self.assertTrue(any(w.startswith("1 pre form(s) came after") for w in self.get("/v1/pilot/report")["warnings"]))

    def test_a_post_form_must_match_the_version_of_the_pre_form(self):
        code = self.learner()
        self.send(code, "pre", 8)
        self.rows("UPDATE pilot_submissions SET form_id = 'form_pre_v1'")
        self.assertEqual(self.send(code, "post", 8, status=409)["detail"], "forms_changed_since_pre")

    def test_always_choosing_one_letter_gains_nothing(self):
        for letter in "abcd":
            share = [sum(i.answer == letter for i in PACK.forms[phase].items) for phase in ("pre", "post")]
            self.assertEqual(share, [4, 4])

    def test_bad_submissions(self):
        code = self.learner()
        self.send(code, "pre", 1, status=409, answers={"m_add_carry_p1": "a"})
        self.send(code, "pre", 1, status=422, answers={"x": "z"})
        self.send(code, "pre", 1, status=422, score=100)
        self.send("L-NOBODY", "pre", 1, status=404)

    def test_forms_do_not_reveal_answers(self):
        self.assertNotIn("answer", str(self.get("/v1/pilot/forms/pre", self.device)))
        self.assertEqual(self.client.get("/v1/pilot/forms/mid", headers=self.device).status_code, 422)

    def test_report_is_scoped_to_the_class_but_admin_sees_all(self):
        self.send(self.learner(), "pre", 6)
        teacher, _ = self.new_class()
        self.assertEqual(self.get("/v1/pilot/report", teacher)["programme"]["missing_post"], 0)
        with mock.patch.dict(os.environ, {"PADHAI_DB": str(self.path)}):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(admin.main(["pilot-report"]), 0)
                self.assertEqual(admin.main(["check-content"]), 0)
                self.assertEqual(admin.main(["create-class"]), 0)
        self.assertIn('"missing_post": 1', output.getvalue())
        self.assertIn("OK: 16 skills, 94 items", output.getvalue())
        token = output.getvalue().strip().rsplit(" ", 1)[1]
        self.assertEqual(self.get("/v1/learners", {"Authorization": f"Bearer {token}"}), [])
