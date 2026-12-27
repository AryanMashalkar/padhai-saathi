import unittest
from datetime import date, datetime, timedelta, timezone

from padhai.teacher import MAX_GROUP, Group, _questions, groups, heatmap, next_school_day, plan, quiet_learners
from tests.helpers import NOW, PACK, ApiTest, history

PLACE_VALUE_GAP = history(
    ("m_add_carry_p1", "no_regroup"), ("m_add_carry_p2", "no_regroup"), ("m_place_value_p1", "no_regroup"),
    ("m_place_value_p3", "no_regroup"), ("m_count_100_p1", "right"), ("m_count_100_p2", "right"),
)
SUBTRACTION_GAP = history(("m_sub_borrow_p1", "small_from_large"), ("m_sub_borrow_p2", "small_from_large"))
READING_GAP = history(("r_words_p1", "vowel_sign_changed"), ("r_words_p3", "vowel_sign_changed"))


class Groups(unittest.TestCase):
    def test_children_are_grouped_by_root_cause_not_by_the_question_they_missed(self):
        found = groups({"A": PLACE_VALUE_GAP, "B": SUBTRACTION_GAP, "C": PLACE_VALUE_GAP, "D": []}, PACK)
        self.assertEqual([(g.root_skill, g.learners) for g in found],
                         [("m_place_value", ("A", "C")), ("m_sub_borrow", ("B",))])
        self.assertEqual((found[0].misconception, found[0].strong_evidence), ("no_regroup", ("A", "C")))
        self.assertEqual(found[1].strong_evidence, ())

    def test_groups_stay_small(self):
        found = groups({f"L{n:02}": PLACE_VALUE_GAP for n in range(14)}, PACK)
        self.assertEqual([len(g.learners) for g in found], [6, 6, 2])
        self.assertEqual(len({c for g in found for c in g.learners}), 14)
        self.assertLessEqual(max(len(g.learners) for g in found), MAX_GROUP)

    def test_one_child_can_need_maths_and_reading(self):
        later = [type(a)(**(vars(a) | {"event_id": a.event_id + "r"})) for a in READING_GAP]
        roots = {g.root_skill for g in groups({"A": PLACE_VALUE_GAP + later}, PACK)}
        self.assertEqual(roots, {"m_place_value", "r_words"})

    def test_heatmap(self):
        result = heatmap({"A": PLACE_VALUE_GAP, "D": []}, PACK)
        self.assertEqual(len(result["skills"]), 16)
        self.assertEqual(result["rows"][0]["skills"]["m_place_value"]["status"], "weak")
        self.assertEqual(result["rows"][0]["skills"]["m_count_100"]["status"], "secure")
        self.assertEqual(result["rows"][1], {"learner": "D", "skills": {}})


class Plan(unittest.TestCase):
    def test_fifteen_minutes_in_two_languages(self):
        for gap in (PLACE_VALUE_GAP, SUBTRACTION_GAP, READING_GAP):
            result = plan({"A": gap}, PACK, NOW)
            self.assertEqual(sum(step["minutes"] for step in result["steps"]), 15)
            for step in result["steps"]:
                self.assertRegex(step["mr"], "[\u0900-\u097f]")
                self.assertNotRegex(step["en"], "[\u0900-\u097f]" if gap is not READING_GAP else "$^")

    def test_every_skill_and_misconception_can_make_a_plan(self):
        for item in PACK.items.values():
            for option in item.options:
                if option.misconception:
                    pair = [(item.id, option.misconception)] * 2
                    steps = plan({"A": history(*pair)}, PACK, NOW)["steps"]
                    self.assertEqual(sum(s["minutes"] for s in steps), 15, item.id)

    def test_the_exit_check_can_reveal_the_shared_mistake(self):
        """For every misconception and every skill that offers it."""
        for misconception, items in PACK.revealing.items():
            for root in {i.skill for i in items} | {PACK.misconceptions[misconception].root_skill}:
                questions = _questions(Group(root, ("L",), (), misconception), PACK)
                self.assertEqual(len({q.id for q in questions}), 3)
                for question in questions:
                    self.assertIn(misconception, [o.misconception for o in question.options])

    def test_a_mistake_of_one_child_is_not_the_groups(self):
        plain = history(*[(f"m_place_value_p{n}", "digits_swapped" if n in (2, 5) else "face_value") for n in (1, 2, 5)])
        found = groups({"A": PLACE_VALUE_GAP, "B": plain, "C": plain}, PACK)
        self.assertEqual((found[0].learners, found[0].misconception), (("A", "B", "C"), None))

    def test_a_guessing_child_is_listed_but_not_grouped(self):
        guess = history(
            ("m_add_carry_p1", "face_value"), ("m_sub_borrow_p1", "forgets_reduce"), ("m_mul_groups_p1", "right"),
            ("m_division_p1", "divide_as_times"), ("m_mul_2digit_p1", "no_regroup"),
            ("m_fraction_p1", "part_to_part"), ("m_word_problem_p1", "wrong_operation"), ("m_compare_p1", "right"),
            ("m_count_100_p1", "ekon"), ("m_count_100_p2", "right"), ("m_count_100_p3", "before_after"),
            ("m_sub_borrow_p2", "small_from_large"),
        )
        result = plan({"A": PLACE_VALUE_GAP, "G": guess}, PACK, NOW)
        self.assertEqual((result["group"]["learners"], result["may_be_guessing"]), (("A",), ["G"]))

    def test_no_evidence_means_no_group(self):
        result = plan({"A": []}, PACK, NOW)
        self.assertEqual((result["group"], result["steps"]), (None, []))
        self.assertIn("Not enough evidence", result["note"]["en"])

    def test_tomorrow_is_in_indian_time_and_skips_sunday(self):
        self.assertEqual(next_school_day(NOW), date(2026, 12, 28))  # Saturday to Monday
        evening = datetime(2026, 12, 28, 19, 0, tzinfo=timezone.utc)  # already Tuesday in India
        self.assertEqual(next_school_day(evening), date(2026, 12, 30))


class NotTaughtYet(ApiTest):
    FRACTIONS = history(("m_fraction_p1", "part_to_part"), ("m_fraction_p3", "part_to_part"),
                        ("m_fraction_p2", "big_denominator"))

    def test_an_untaught_topic_is_no_gap_in_any_teacher_view(self):
        """Fractions belong to Class 4. A Class 3 child who fails them has no gap."""
        child, taught = {"A": self.FRACTIONS}, {"A": PACK.taught(3)}
        self.assertEqual([g.root_skill for g in groups(child, PACK)], ["m_fraction"])
        self.assertEqual(groups(child, PACK, taught), [])
        self.assertIsNone(plan(child, PACK, NOW, taught)["group"])
        cell = heatmap(child, PACK, taught)["rows"][0]["skills"]["m_fraction"]
        self.assertEqual((cell["attempts"], cell["status"]), (3, "not_taught_yet"))

    def test_the_plan_of_a_mixed_group_asks_nothing_new_to_a_younger_child(self):
        """Both need division. The older one also shows a fraction mistake, which Class 3 has not met."""
        division = [("m_division_p1", "divide_as_times"), ("m_division_p2", "divide_as_minus")]
        younger = history(*division, ("m_division_p3", "group_missed"))
        older = history(*[(f"m_fraction_p{n}", "big_denominator") for n in (2, 6, 7)], *division)
        taught = {"A": PACK.taught(3), "B": PACK.taught(5)}
        self.assertEqual(groups({"B": older}, PACK, taught)[0].misconception, "big_denominator")
        [group] = groups({"A": younger, "B": older}, PACK, taught)
        self.assertEqual((group.root_skill, group.learners, group.misconception), ("m_division", ("A", "B"), None))
        steps = plan({"A": younger, "B": older}, PACK, NOW, taught)["steps"]
        self.assertNotIn("fraction", str(steps))

    def put(self, skills, status=200, headers=None):
        reply = self.client.put("/v1/class/not-yet-taught", headers=headers or self.teacher, json={"skills": skills})
        self.assertEqual(reply.status_code, status, reply.text)
        return reply.json()

    def test_the_teachers_list_is_respected_everywhere(self):
        code = self.learner(grade=4)
        self.sync([self.event(code, n, f"m_division_p{n}", "divide_as_times") for n in (1, 2, 3)])
        diagnosis, following = f"/v1/learners/{code}/diagnosis", f"/v1/learners/{code}/next-item"
        self.assertEqual(self.get(diagnosis)["root_skill"], "m_division")
        self.assertEqual(self.get("/v1/class/not-yet-taught"), {"skills": [], "not_asked": []})
        # What builds on division waits as well.
        self.assertEqual(self.put(["m_division"]), {"skills": ["m_division"], "not_asked": ["m_division", "m_fraction"]})
        self.assertIsNone(self.get(diagnosis)["root_skill"])
        self.assertNotIn(self.get(following)["item"]["skill"], ("m_division", "m_fraction"))
        self.assertIsNone(self.get("/v1/class/plan")["group"])
        self.assertEqual(self.get("/v1/class/groups"), [])
        self.assertEqual(self.get("/v1/class/heatmap")["rows"][0]["skills"]["m_division"]["status"], "not_taught_yet")
        other, _ = self.new_class()
        self.assertEqual(self.get("/v1/class/not-yet-taught", other)["skills"], [])
        self.put([])  # taught now: the old answers count again
        self.assertEqual(self.get(diagnosis)["root_skill"], "m_division")

    def test_bad_lists_are_refused(self):
        self.put(["m_division"])
        self.assertEqual(self.put(["nothing"], 422)["detail"], "unknown_skill")
        self.assertEqual(self.put(["m_place_value"], 422)["detail"], "taught_in_an_earlier_class")
        self.put(["m_division"], 403, self.device)
        self.assertEqual(self.get("/v1/class/not-yet-taught")["skills"], ["m_division"])

    def test_a_class_3_child_who_fails_class_4_work_has_no_gap(self):
        code = self.learner(grade=3)
        self.sync([self.event(code, n, f"m_fraction_p{n}", "part_to_part") for n in (1, 3)])
        self.assertIsNone(self.get(f"/v1/learners/{code}/diagnosis")["root_skill"])
        self.assertEqual(self.get("/v1/class/groups"), [])


class Quiet(ApiTest):
    def test_quiet_children(self):
        old = [type(a)(**(vars(a) | {"occurred_at": "2026-12-01T00:00:00.000000Z"})) for a in READING_GAP]
        quiet = quiet_learners({"A": PLACE_VALUE_GAP, "B": old, "C": []}, NOW)
        self.assertEqual([q["learner"] for q in quiet], ["C", "B"])

    def test_routes(self):
        waiting, silent, active = self.learner(consent=False), self.learner(), self.learner()
        self.sync([self.event(active, 1, choice="no_regroup"),
                   self.event(active, 2, "m_add_carry_p2", "no_regroup")])
        result = self.get("/v1/class/quiet")
        self.assertEqual(result["waiting_for_consent"], [waiting])
        self.assertEqual([q["learner"] for q in result["no_recent_answers"]], [silent])
        self.assertEqual(self.get("/v1/class/groups")[0]["learners"], [active])
        self.assertEqual(self.get("/v1/class/plan")["group"]["root_skill"], "m_add_carry")
        self.assertNotIn(waiting, str(self.get("/v1/class/heatmap")))
        self.now += timedelta(days=8)
        self.assertEqual(len(self.get("/v1/class/quiet")["no_recent_answers"]), 2)

    def test_device_content_hides_the_pilot_forms(self):
        content = self.get("/v1/content", self.device)
        self.assertEqual(content["pack"]["review_status"], "draft - needs teacher review")
        sent = {i["id"] for i in content["items"]}
        self.assertFalse(sent & {i.id for f in PACK.forms.values() for i in f.items})
        self.assertEqual(self.client.get("/v1/health").json()["status"], "ok")

    def test_next_item_does_not_reveal_the_answer(self):
        reply = self.get(f"/v1/learners/{self.learner()}/next-item", self.device)
        self.assertEqual(set(reply["item"]), {"id", "skill", "prompt", "options"})
        self.assertEqual({key for o in reply["item"]["options"] for key in o}, {"id", "text"})
