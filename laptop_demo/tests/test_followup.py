from padhai.followup import hint, states

from tests.helpers import PACK, ApiTest


class HintTest(ApiTest):
    def test_no_hint_ever_contains_the_answer(self):
        for item in PACK.items.values():
            for option in item.options:
                if option.id != item.answer:
                    text = hint(PACK, item.id, option.id)["hint"]
                    for part in text.values():
                        self.assertFalse(states(part, item.option(item.answer).text), item.id)

    def test_over_http(self):
        item = PACK.items["m_add_carry_p1"]
        wrong = next(o.id for o in item.options if o.id != item.answer)
        reply = self.get(f"/v1/items/{item.id}/hint?chosen_option={wrong}", self.device)
        self.assertFalse(reply["correct"])
        self.assertEqual(self.client.get(f"/v1/items/nope/hint?chosen_option=a", headers=self.device).status_code, 404)


class FollowUpTest(ApiTest):
    URL = "/v1/class/follow-up?skill=m_add_carry&since=2026-12-26&learner="

    def test_before_and_after_the_session(self):
        code = self.learner()
        self.sync([self.event(code, 1, choice="no_regroup", occurred_at="2026-12-24T05:00:00+00:00")])
        self.assertEqual(self.get(self.URL + code)[0]["result"], "ask_more_questions")
        self.sync([self.event(code, n, occurred_at=f"2026-12-26T05:0{n}:00+00:00") for n in (2, 3)])
        row = self.get(self.URL + code)[0]
        self.assertEqual(row["before"], {"right": 0, "answers": 1})
        self.assertEqual(row["after"], {"right": 2, "answers": 2})
        self.assertEqual(row["result"], "now_secure")
        self.assertEqual(self.get("/v1/class/usage")[0]["answers"], 3)

    def test_another_class_and_a_tablet_cannot_read_it(self):
        code = self.learner()
        other_teacher, _ = self.new_class()
        self.assertEqual(self.client.get(self.URL + code, headers=other_teacher).status_code, 404)
        self.assertEqual(self.client.get(self.URL + code, headers=self.device).status_code, 403)
        self.assertEqual(self.get("/v1/class/usage", other_teacher), [])
