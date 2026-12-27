"""Three things added after comparing with larger tutors: a hint instead of the answer, a check that
the teacher's session worked, and how much each child used the tool. All are computed from what is
already stored, so there is no new table and erasing a child needs no new code."""
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from .content import Pack
from .db import utc_text
from .learner import Attempt
from .teacher import INDIA

History = dict[str, list[Attempt]]
FAMILY = json.loads((Path(__file__).parent / "family.json").read_text(encoding="utf-8"))  # hints and home activities
MIN_ANSWERS = 2  # the same bar as "secure" in learner.py: at least 2 answers and 75% right


def states(text: str, answer: str) -> bool:
    """Is the answer written in the text as a word or number of its own?"""
    edge = r"[\s.,?!‘’'\"():;=+×÷−–-]"
    return re.search(rf"(^|{edge}){re.escape(answer)}($|{edge})", text) is not None


def hint(pack: Pack, item_id: str, chosen_option: str) -> dict:
    """After a wrong answer, show the idea behind the skill. Never the answer to this question."""
    item = pack.items[item_id]
    if chosen_option == item.answer:
        return {"correct": True, "hint": None}
    card = pack.cards[item.skill]
    right = item.option(item.answer).text
    text = card.body.model_dump()
    if any(states(part, right) for part in text.values()):  # the card happens to state this answer
        own = FAMILY[item.skill]["hint"]
        text = {"mr": own, "en": "Think about the method again. If you are stuck, ask your teacher."}
        if states(own, right):
            text["mr"] = "पुन्हा सावकाश विचार कर. अडले तर शिक्षकांना विचार."
    return {"correct": False, "hint": text}


def follow_up(history: History, skill_id: str, session_day: date, learners: list[str]) -> list[dict]:
    """Did the session help? Compare each child's answers on the skill before and from the session day.
    This is not proof that the session caused a change: there is no comparison group."""
    start = utc_text(datetime.combine(session_day, datetime.min.time(), INDIA))
    rows = []
    for code in sorted(set(learners)):
        mine = [a for a in history[code] if a.skill_id == skill_id]
        before = [a for a in mine if a.occurred_at < start]
        after = [a for a in mine if a.occurred_at >= start]
        right_before, right_after = sum(a.is_correct for a in before), sum(a.is_correct for a in after)
        if len(after) < MIN_ANSWERS:
            result = "ask_more_questions"
        elif 4 * right_after >= 3 * len(after):
            result = "now_secure"
        else:
            result = "still_needs_help"
        rows.append({"learner": code, "before": {"right": right_before, "answers": len(before)},
                     "after": {"right": right_after, "answers": len(after)}, "result": result})
    return rows


def usage(history: History, now: datetime, days: int = 7) -> list[dict]:
    """Answers and active days per child. Large programmes found that use goes with learning."""
    cutoff = utc_text(now - timedelta(days=days))
    rows = []
    for code, attempts in sorted(history.items()):
        recent = [a.occurred_at for a in attempts if a.occurred_at >= cutoff]
        active = {datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(INDIA).date() for t in recent}
        rows.append({"learner": code, "answers": len(recent), "active_days": len(active)})
    return rows
