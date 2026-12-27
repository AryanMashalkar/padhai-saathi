"""Learner model: Bayesian Knowledge Tracing (BKT), and a plain status rule. Pure functions, no I/O.

BKT gives the mastery number on the teacher's heatmap. The status that the diagnosis uses is simpler:
a child has to be able to follow it from the marks alone. In tuning, adding BKT to it changed nothing.

The state is never stored. It is replayed from the attempt events in a fixed order, which is why
late, repeated or shuffled sync cannot change it.

The four parameters are textbook-style DEFAULTS. They are NOT calibrated on real children.
"""
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class BktParameters:
    known_at_start: float = 0.40  # chance the child already knows a skill before any question
    learn: float = 0.15  # chance of learning it from one practice question
    slip: float = 0.10  # chance of a wrong answer although the skill is known
    guess: float = 0.25  # chance of a right answer by guessing (1 in 4 options)


DEFAULTS = BktParameters()
MIN_ATTEMPTS = 2  # fewer attempts than this is never enough to judge a skill
RECENT = 6  # the status looks at this many latest answers
SECURE_SHARE = 0.75  # "secure": at least this share of them right
WEAK_SHARE = 0.5  # "weak": at most this share right ...
WEAK_WRONG = 2  # ... and at least this many wrong


@dataclass(frozen=True)
class Attempt:
    event_id: str
    item_id: str
    skill_id: str
    is_correct: bool
    misconception_id: str | None
    occurred_at: str  # UTC, fixed width, so text order is time order
    device_id: str = ""
    sequence: int = 0  # the tablet's own count of its answers, from 1; 0 means it was not recorded


@dataclass(frozen=True)
class SkillState:
    mastery: float
    attempts: int
    correct: int
    recent: tuple[bool, ...] = ()  # the latest answers, right or wrong

    @property
    def status(self) -> str:
        if self.attempts < MIN_ATTEMPTS:
            return "unchecked"
        right, asked = sum(self.recent), len(self.recent)
        if right <= WEAK_SHARE * asked and asked - right >= WEAK_WRONG:
            return "weak"
        return "secure" if right >= SECURE_SHARE * asked else "developing"


def in_order(attempts: Iterable[Attempt]) -> list[Attempt]:
    """The one true order. A tablet numbers its answers, and that number decides the order of its own
    answers, so a clock that was changed cannot swap them. Different tablets are merged by time: an answer
    counts as given no earlier than the answers its tablet numbered before it."""
    attempts, latest, given_at = list(attempts), {}, {}
    for a in sorted(attempts, key=lambda a: (a.device_id, a.sequence, a.occurred_at, a.event_id)):
        given_at[a.event_id] = a.occurred_at
        if a.sequence:
            given_at[a.event_id] = latest[a.device_id] = max(a.occurred_at, latest.get(a.device_id, ""))
    return sorted(attempts, key=lambda a: (given_at[a.event_id], a.device_id, a.sequence, a.event_id))


def update(mastery: float, is_correct: bool, p: BktParameters = DEFAULTS) -> float:
    """One BKT step: Bayes' rule on the answer, then a chance of having learned."""
    if is_correct:
        known, unknown = mastery * (1 - p.slip), (1 - mastery) * p.guess
    else:
        known, unknown = mastery * p.slip, (1 - mastery) * (1 - p.guess)
    after_answer = known / (known + unknown)
    return after_answer + (1 - after_answer) * p.learn


def replay(attempts: Iterable[Attempt], p: BktParameters = DEFAULTS) -> dict[str, SkillState]:
    """Mastery of every attempted skill."""
    return replay_ordered(in_order(attempts), p)


def replay_ordered(history: Iterable[Attempt], p: BktParameters = DEFAULTS) -> dict[str, SkillState]:
    """The same, for answers that are already in the one true order."""
    states: dict[str, SkillState] = {}
    for attempt in history:
        old = states.get(attempt.skill_id, SkillState(p.known_at_start, 0, 0))
        states[attempt.skill_id] = SkillState(
            mastery=update(old.mastery, attempt.is_correct, p),
            attempts=old.attempts + 1,
            correct=old.correct + attempt.is_correct,
            recent=(*old.recent, attempt.is_correct)[-RECENT:],
        )
    return states
