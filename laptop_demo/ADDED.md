# Added on 26 December 2026 (not independently reviewed)

177 tests pass (173 original, 4 new). Demo and content check run. Made from version 3 in the handoff zip.

| Endpoint | Who | What |
|---|---|---|
| GET /v1/items/{item_id}/hint?chosen_option=b | T, D | After a wrong answer: the lesson idea, never the answer. 72 of 94 questions get the lesson card; 22 get "think again, or ask your teacher" |
| GET /v1/class/follow-up?skill=m_add_carry&since=2026-12-29&learner=L-AAA&learner=L-BBB | T | Each child before and after the teacher's session. Not proof the session caused the change |
| GET /v1/class/usage | T | Answers and active days per child, last 7 days |

Changed files: padhai/followup.py (new), tests/test_followup.py (new), padhai/api.py (three routes).
If someone else has changed backend/ since the handoff, copy the two new files and apply only the api.py routes.
