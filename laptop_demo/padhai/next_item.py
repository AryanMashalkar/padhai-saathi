"""Choose the next question. Pure and deterministic: the same history gives the same question."""
from collections.abc import Collection, Iterable, Set
from dataclasses import dataclass

from .content import Item, Pack
from .diagnosis import FOUND, MIN_HITS, chances, diagnose, is_named, skill_statuses
from .learner import Attempt, in_order

ENOUGH_ON_FIRST_STEP = 4  # when a child may be guessing, ask this many easy questions first


@dataclass(frozen=True)
class NextItem:
    item: Item
    reason: str  # same_trap, check_step, practise_root_cause, finish_checking, easy_start or explore


def choose_next(
    attempts: Iterable[Attempt], pack: Pack, grade: int, subject: str = "maths", not_yet_taught: Collection[str] = ()
) -> NextItem:
    """Only asks skills up to the child's class that the teacher has not marked as not taught yet."""
    taught = pack.taught(grade, not_yet_taught)
    history = [a for a in in_order(attempts) if a.skill_id in taught]
    statuses = skill_statuses(history, pack)
    found = diagnose(history, pack, subject)

    if found.check_next and not found.root_skill:
        # The answers look like guessing. Easy questions tell a guesser apart from a child whose gap is deep.
        if sum(a.skill_id == found.check_next for a in history) < ENOUGH_ON_FIRST_STEP:
            return NextItem(_pick(found.check_next, None, history, pack), "easy_start")

    trap = _trap_to_repeat(history, pack, subject, taught)
    if trap and found.check_next not in {i.skill for i in pack.revealing[trap]}:
        return NextItem(_same_trap(trap, history, pack, taught), "same_trap")

    if found.status in FOUND:
        skill = found.check_next or found.root_skill
        reason = "check_step" if found.check_next else "practise_root_cause"
        return NextItem(_pick(skill, found.misconception or _last_mistake(history), history, pack), reason)

    for attempt in reversed(history):
        in_subject = pack.skills[attempt.skill_id].subject == subject
        if in_subject and not attempt.is_correct and statuses[attempt.skill_id] in ("unchecked", "developing"):
            return NextItem(_pick(attempt.skill_id, None, history, pack), "finish_checking")
    return NextItem(_pick(_frontier(history, statuses, pack, grade, subject, taught), None, history, pack), "explore")


def _trap_to_repeat(history: list[Attempt], pack: Pack, subject: str, taught: Set[str]) -> str | None:
    """After a tagged mistake, ask another question with the same trap until it can be named or dropped."""
    trap = _last_mistake(history)
    if trap is None or pack.skills[history[-1].skill_id].subject != subject:
        return None
    tried = chances(trap, history, pack)
    hits = sum(a.misconception_id == trap for a in tried)
    if hits >= MIN_HITS or is_named(trap, history, pack) or len(tried) - hits > 1:
        return None
    return trap if _others_with(trap, history[-1], pack, taught) else None


def _last_mistake(history: list[Attempt]) -> str | None:
    return history[-1].misconception_id if history else None


def _others_with(trap: str, last: Attempt, pack: Pack, taught: Set[str]) -> list[Item]:
    return [i for i in pack.revealing[trap] if i.id != last.item_id and i.skill in taught]


def _same_trap(trap: str, history: list[Attempt], pack: Pack, taught: Set[str]) -> Item:
    """Least used first, then the same skill, then learning order."""
    last = history[-1]
    return min(_others_with(trap, last, pack, taught), key=lambda i: (
        sum(a.item_id == i.id for a in history), i.skill != last.skill_id, pack.order[i.skill]
    ))


def _frontier(
    history: list[Attempt], statuses: dict[str, str], pack: Pack, grade: int, subject: str, taught: Set[str]
) -> str:
    """One question on each skill before a second on any, starting one class below the child's own.
    When every skill is secure, go on with the skills that can still show a mistake not tried yet."""
    skills = [s for s in pack.skills.values() if s.subject == subject and s.id in taught]
    not_secure = [s for s in skills if statuses[s.id] != "secure"]
    met = _traps_met(history, pack)
    untried = [s for s in skills if any(_traps(i) - met for i in pack.items_for(s.id))]

    def rank(skill):
        times = sum(a.skill_id == skill.id for a in history)
        return times, skill.grade < grade - 1, pack.order[skill.id]

    return min(not_secure or untried or skills, key=rank).id


def _traps(item: Item) -> set[str]:
    return {o.misconception for o in item.options if o.misconception}


def _traps_met(history: list[Attempt], pack: Pack) -> set[str]:
    return {trap for a in history if a.item_id in pack.items for trap in _traps(pack.items[a.item_id])}


def _pick(skill_id: str, misconception: str | None, history: list[Attempt], pack: Pack) -> Item:
    """Never the question just answered. Then: least used, can reveal the suspected misconception,
    offers the most wrong answers this child has not met yet, used longest ago, pack order."""
    last_seen = {a.item_id: position for position, a in enumerate(history, start=1)}
    just_answered = history[-1].item_id if history else None
    met = _traps_met(history, pack)

    def rank(item: Item):
        times = sum(a.item_id == item.id for a in history)
        return times, misconception not in _traps(item), -len(_traps(item) - met), last_seen.get(item.id, 0)

    return min((i for i in pack.items_for(skill_id) if i.id != just_answered), key=rank)
