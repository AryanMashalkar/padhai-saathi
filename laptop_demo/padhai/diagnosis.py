"""Find the root cause of a child's mistakes. Pure functions, no I/O.

1. Status of each skill: from the latest answers (learner.py), except that a skill stays weak while a named
   misconception seen there is still open. Right answers to easier questions must not hide it.
2. A misconception is named only when the child fell for it often, compared with the CHANCES they had:
   the questions that offered that trap. A random guesser falls for every trap now and then.
3. From each failing skill, walk back through every skill that is not yet secure. Only a secure skill
   stops the walk; one right answer out of two does not. The root cause is the earliest weak skill
   found. The focus is the most advanced weak skill it explains: the mistake the teacher sees.
4. Separate roots stay separate. A misconception is attached to a root only if it belongs there.
5. "strong_evidence" needs every step just before the root to be secure, clearly more wrong than right
   answers on the root itself (or a named misconception), AND answers that pure guessing would rarely give.
   A careless child slips everywhere, but seldom gets most of one skill wrong. Otherwise the result is "likely" and names the skill to check next.
6. If the answers look like guessing, name no cause. Say "may be guessing" only after a few easy
   questions too: a child with one deep gap can look the same at first.
7. Skills the child has not been taught yet are left out from the start.
"""
from collections.abc import Iterable, Set
from dataclasses import dataclass
from math import comb

from .content import Pack
from .learner import DEFAULTS, Attempt, in_order, replay_ordered

STRONG = "strong_evidence"
FOUND = (STRONG, "likely")
GUESSING = "may_be_guessing"

MIN_HITS = 3  # a misconception is named after this many wrong answers of that kind ...
MIN_SHARE = 0.6  # ... in at least this share of the chances ...
RECENT_CHANCES = 8  # ... among the latest ones, so an old habit does not count for ever
CLEAR_HITS = 4  # needed instead of MIN_HITS when all the other answers look random
SUSPECT_HITS = 2  # enough to look into a misconception, not to name it
STRONG_WRONG = 3  # strong evidence needs this many wrong answers on the root ...
STRONG_WRONG_SHARE = 0.6  # ... and at least this share wrong
ENOUGH_ANSWERS = 8  # fewer answers than this are too few to suspect guessing ...
CALL_GUESSING = 12  # ... and fewer than this are too few to say so
PER_SKILL = 4  # latest answers per skill in the guessing check, so long practice cannot dominate
KNOWN_ANSWERS, KNOWN_SHARE = 4, 0.8  # one skill answered this well is not guessing
RARE = 0.05  # guessing gives this many right answers less than 1 time in 20


@dataclass(frozen=True)
class OtherRoot:
    """A second weak step that the main root cause does not explain."""

    root_skill: str
    misconception: str | None


@dataclass(frozen=True)
class Diagnosis:
    status: str  # strong_evidence, likely, may_be_guessing, no_gap_found or not_enough_evidence
    explanation: dict[str, str]
    focus_skill: str | None = None
    root_skill: str | None = None
    misconception: str | None = None
    check_next: str | None = None
    other_roots: tuple[OtherRoot, ...] = ()
    evidence: tuple[str, ...] = ()  # event ids


@dataclass(frozen=True)
class _Branch:
    root: str
    weak: frozenset[str]  # the root and every weak skill that leads back to it
    misconception: str | None


def diagnose(
    attempts: Iterable[Attempt], pack: Pack, subject: str | None = None, taught: Set[str] | None = None
) -> Diagnosis:
    """Diagnose one child. With a subject, only mistakes in that subject start the walk, but the
    walk may cross subjects: a word problem can fail because of reading.

    `taught` is Pack.taught(...) for this child. Answers on other skills are left out, because not knowing
    a topic that was never taught is not a gap. Without it, every skill counts."""
    history = [a for a in in_order(attempts) if taught is None or a.skill_id in taught]
    statuses = skill_statuses(history, pack)
    started = [a for a in history if subject in (None, pack.skills[a.skill_id].subject)]
    guessing = looks_like_guessing(started)
    branches = _branches(started, history, statuses, pack)

    if guessing and len(started) >= ENOUGH_ANSWERS and not _clear_habit(branches, history, pack):
        return _may_be_guessing(started, pack)
    if not branches:
        return _nothing_found(started, statuses)

    main, *others = branches
    check_next = _check_next(main, history, statuses, pack)
    if check_next is None and guessing and main.misconception is None:
        check_next = _latest(pack.skills[main.root].prerequisites, pack) or main.root
    focus = max(main.weak, key=pack.order.get)
    used = main.weak | set(pack.skills[main.root].prerequisites)
    return Diagnosis(
        status="likely" if check_next else STRONG,
        explanation=_explain(focus, main, check_next, others, history, pack),
        focus_skill=focus,
        root_skill=main.root,
        misconception=main.misconception,
        check_next=check_next,
        other_roots=tuple(OtherRoot(b.root, b.misconception) for b in others),
        evidence=tuple(
            a.event_id for a in history
            if a.skill_id in used or (main.misconception and a.misconception_id == main.misconception)
        ),
    )


def skill_statuses(history: list[Attempt], pack: Pack) -> dict[str, str]:
    """Status of every skill in the pack: unchecked, weak, developing or secure."""
    statuses = dict.fromkeys(pack.skills, "unchecked")
    statuses |= {skill_id: state.status for skill_id, state in replay_ordered(history).items()}
    for misconception in {a.misconception_id for a in history if a.misconception_id}:
        if is_named(misconception, history, pack) and _still_open(misconception, history, pack):
            seen_in = {a.skill_id for a in history if a.misconception_id == misconception}
            checked = [s for s in seen_in if statuses[s] != "unchecked"]
            if checked:
                statuses[min(checked, key=pack.order.get)] = "weak"
    return statuses


def chances(misconception: str, history: list[Attempt], pack: Pack) -> list[Attempt]:
    """The latest answers to questions that offered this wrong answer."""
    offered = {i.id for i in pack.revealing[misconception]}
    return [a for a in history if a.item_id in offered][-RECENT_CHANCES:]


def is_named(misconception: str, history: list[Attempt], pack: Pack) -> bool:
    """Seen often enough, on at least two different questions, to tell the teacher about it."""
    return _seen(misconception, history, pack, MIN_HITS)


def _seen(misconception: str, history: list[Attempt], pack: Pack, min_hits: int) -> bool:
    tried = chances(misconception, history, pack)
    hits = [a for a in tried if a.misconception_id == misconception]
    return (
        len(hits) >= min_hits
        and len({a.item_id for a in hits}) >= 2
        and len(hits) >= MIN_SHARE * len(tried)
    )


def _still_open(misconception: str, history: list[Attempt], pack: Pack) -> bool:
    """One right answer to a question with the same trap closes it, until it is seen again."""
    return not chances(misconception, history, pack)[-1].is_correct


def looks_like_guessing(answers: list[Attempt]) -> bool:
    """True if a child who picks at random would often get this many right, and no skill is clearly known."""
    for state in replay_ordered(answers).values():
        if len(state.recent) >= KNOWN_ANSWERS and sum(state.recent) >= KNOWN_SHARE * len(state.recent):
            return False
    counted: dict[str, int] = {}
    total = right = 0
    for attempt in reversed(answers):
        counted[attempt.skill_id] = counted.get(attempt.skill_id, 0) + 1
        if counted[attempt.skill_id] <= PER_SKILL:
            total += 1
            right += attempt.is_correct
    p = DEFAULTS.guess
    return sum(comb(total, k) * p**k * (1 - p) ** (total - k) for k in range(right, total + 1)) > RARE


def _branches(
    started: list[Attempt], history: list[Attempt], statuses: dict[str, str], pack: Pack
) -> list[_Branch]:
    """One branch per root cause, the best supported first."""
    failing = {a.skill_id for a in started if statuses[a.skill_id] == "weak"} or _suspected(started, statuses, pack)
    behind = {skill_id: _weak_behind(skill_id, statuses, pack) for skill_id in failing}
    roots = {r for found in behind.values() for r in found if _weak_behind(r, statuses, pack) == {r}}
    branches = []
    for root in roots:
        weak = {root}.union(*(
            {s for s in found if root in _weak_behind(s, statuses, pack)} for found in behind.values()
        ))
        branches.append(_Branch(root, frozenset(weak), _linked_misconception(root, weak, history, pack)))
    return sorted(branches, key=lambda b: (b.misconception is None, -len(b.weak), pack.order[b.root]))


def _clear_habit(branches: list[_Branch], history: list[Attempt], pack: Pack) -> bool:
    """Among otherwise random answers, a misconception needs more behind it before it is believed."""
    return any(b.misconception and _seen(b.misconception, history, pack, CLEAR_HITS) for b in branches)


def _suspected(started: list[Attempt], statuses: dict[str, str], pack: Pack) -> set[str]:
    """No skill is weak yet, but the same mistake on two questions is a reason to look deeper."""
    for attempt in reversed(started):
        if attempt.misconception_id and statuses[attempt.skill_id] != "secure":
            if _seen(attempt.misconception_id, started, pack, SUSPECT_HITS):
                return {attempt.skill_id}
    return set()


def _weak_behind(skill_id: str, statuses: dict[str, str], pack: Pack) -> set[str]:
    """The skill plus every weak skill reachable without passing through a secure one."""
    weak, seen, to_visit = {skill_id}, {skill_id}, list(pack.skills[skill_id].prerequisites)
    while to_visit:
        current = to_visit.pop()
        if current in seen or statuses[current] == "secure":
            continue
        seen.add(current)
        if statuses[current] == "weak":
            weak.add(current)
        to_visit.extend(pack.skills[current].prerequisites)
    return weak


def _linked_misconception(root: str, weak: set[str], history: list[Attempt], pack: Pack) -> str | None:
    """The named misconception seen most in this branch, if it can belong to this root."""
    hits: dict[str, int] = {}
    for attempt in history:
        if attempt.misconception_id and attempt.skill_id in weak:
            hits[attempt.misconception_id] = hits.get(attempt.misconception_id, 0) + 1
    fitting = [
        m for m in hits
        if pack.misconceptions[m].root_skill in pack.up_to[root] and is_named(m, history, pack)
    ]
    return min(fitting, key=lambda m: (-hits[m], m), default=None)


def _check_next(
    branch: _Branch, history: list[Attempt], statuses: dict[str, str], pack: Pack
) -> str | None:
    """The next skill to test before the evidence can be called strong."""
    before = pack.skills[branch.root].prerequisites
    on_root = [a.is_correct for a in history if a.skill_id == branch.root]
    wrong = on_root.count(False)
    clearly_wrong = wrong >= STRONG_WRONG and wrong >= STRONG_WRONG_SHARE * len(on_root)
    if statuses[branch.root] == "weak":
        unsettled = [s for s in before if statuses[s] != "secure"]
    else:
        unsettled = [branch.root]
    if not unsettled and not branch.misconception and not clearly_wrong:
        return branch.root
    # Start with the skill that the child's repeated mistake points to.
    for attempt in reversed(history):
        if attempt.misconception_id and attempt.skill_id in branch.weak:
            suspect = pack.misconceptions[attempt.misconception_id].root_skill
            if suspect in pack.up_to[branch.root] and statuses[suspect] == "unchecked":
                if _seen(attempt.misconception_id, history, pack, SUSPECT_HITS):
                    return suspect
    return _latest(unsettled, pack)


def _latest(skills: Iterable[str], pack: Pack) -> str | None:
    return max(skills, key=pack.order.get, default=None)


def _may_be_guessing(started: list[Attempt], pack: Pack) -> Diagnosis:
    """No cause either way. `check_next` is the first step: easy questions tell a guesser from a deep gap."""
    right = sum(a.is_correct for a in started)
    first = next(s for s in pack.skills.values() if s.subject == pack.skills[started[-1].skill_id].subject)
    if len(started) < CALL_GUESSING:
        return Diagnosis(
            status="not_enough_evidence",
            check_next=first.id,
            explanation={
                "mr": f"{len(started)} पैकी {right} उत्तरे बरोबर. एवढ्यावरून कारण सांगता येत नाही."
                      f" आधी ‘{first.name.mr}’ वरचे सोपे प्रश्न विचारा.",
                "en": f"{right} of {len(started)} answers are right. That is too little to name a cause."
                      f" Ask easy questions on '{first.name.en}' first.",
            },
        )
    return Diagnosis(
        status=GUESSING,
        check_next=first.id,
        explanation={
            "mr": f"{len(started)} पैकी {right} उत्तरे बरोबर. ही उत्तरे अंदाजाने दिलेली असू शकतात, म्हणून कारण सांगता येत नाही."
                  f" मुलाजवळ बसून ‘{first.name.mr}’ पासून तोंडी विचारा. कदाचित अगदी पहिली पायरीच कच्ची असेल.",
            "en": f"{right} of {len(started)} answers are right. This may be guessing, so no cause is named."
                  f" Sit with the child and ask aloud, starting from '{first.name.en}'."
                  " The very first step may also be the weak one.",
        },
    )


def _nothing_found(history: list[Attempt], statuses: dict[str, str]) -> Diagnosis:
    checked = any(statuses[a.skill_id] != "unchecked" for a in history) or len(history) >= ENOUGH_ANSWERS
    open_mistake = any(not a.is_correct and statuses[a.skill_id] == "unchecked" for a in history)
    if checked and not open_mistake:
        return Diagnosis(
            status="no_gap_found",
            explanation={
                "mr": "आतापर्यंतच्या उत्तरांत कोणतीही कच्ची पायरी दिसली नाही.",
                "en": "The answers so far do not show a weak step.",
            },
        )
    return Diagnosis(
        status="not_enough_evidence",
        explanation={
            "mr": "अजून पुरेशी उत्तरे नाहीत. कारण सांगण्याआधी आणखी प्रश्न हवेत.",
            "en": "Not enough evidence yet. More questions are needed before naming a cause.",
        },
    )


def _explain(focus, main: _Branch, check_next, others: list[_Branch], history, pack: Pack) -> dict[str, str]:
    states = replay_ordered(history)
    name = lambda skill_id: pack.skills[skill_id].name  # noqa: E731
    root, at, deep = main.root, states[focus], states[main.root]
    mr = [f"‘{name(focus).mr}’: {at.attempts} पैकी {at.correct} उत्तरे बरोबर."]
    en = [f"'{name(focus).en}': {at.correct} of {at.attempts} right."]
    if root != focus:
        mr.append(f"त्यामागची कच्ची पायरी: ‘{name(root).mr}’ ({deep.attempts} पैकी {deep.correct} बरोबर).")
        en.append(f"The weak step behind it: '{name(root).en}' ({deep.correct} of {deep.attempts} right).")
    if main.misconception:
        tried = chances(main.misconception, history, pack)
        hits = sum(a.misconception_id == main.misconception for a in tried)
        text = pack.misconceptions[main.misconception].name
        mr.append(f"अशी चूक होऊ शकणाऱ्या {len(tried)} पैकी {hits} प्रश्नांत एकच चूक दिसली: {text.mr}.")
        en.append(f"The same mistake appeared in {hits} of the {len(tried)} questions that allow it: {text.en}.")
    if check_next:
        mr.append(f"अजून खात्री नाही. पुढे ‘{name(check_next).mr}’ तपासा.")
        en.append(f"Not certain yet. Check '{name(check_next).en}' next.")
    else:
        for skill_id in pack.skills[root].prerequisites:
            before = states[skill_id]
            mr.append(f"आधीची पायरी ‘{name(skill_id).mr}’: {before.attempts} पैकी {before.correct} बरोबर.")
            en.append(f"The step before, '{name(skill_id).en}': {before.correct} of {before.attempts} right.")
        mr.append("पुरावा भक्कम आहे, पण खात्री शिक्षकांनी करावी.")
        en.append("The evidence is strong, but the teacher should confirm it with the child.")
    for other in others:
        mr.append(f"वेगळी कच्ची पायरी: ‘{name(other.root).mr}’.")
        en.append(f"A separate weak step: '{name(other.root).en}'.")
    return {"mr": " ".join(mr), "en": " ".join(en)}
