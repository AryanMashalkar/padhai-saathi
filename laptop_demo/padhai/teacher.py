"""Teacher view: heatmap, groups by root cause, tomorrow's 15 minutes, and who has gone quiet."""
from collections import Counter
from collections.abc import Collection, Iterable, Mapping, Set
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta, timezone

from .content import Item, Pack
from .db import utc_text
from .diagnosis import FOUND, GUESSING, STRONG, diagnose, skill_statuses
from .expressions import to_ascii
from .learner import Attempt, in_order, replay_ordered

History = dict[str, list[Attempt]]  # learner code -> attempts
Taught = Mapping[str, Set[str]]  # learner code -> Pack.taught(...); a child who is left out was taught everything
MAX_GROUP = 6
QUESTIONS_IN_PLAN = 3
NOT_TAUGHT = "not_taught_yet"
QUIET_AFTER = timedelta(days=7)
INDIA = timezone(timedelta(hours=5, minutes=30))


@dataclass(frozen=True)
class Group:
    root_skill: str
    learners: tuple[str, ...]
    strong_evidence: tuple[str, ...]  # the rest are "likely": the plan's last step checks them
    misconception: str | None  # only if at least half of the group shows it


def heatmap(history: History, pack: Pack, taught: Taught = {}) -> dict:
    """Answers on a skill the child has not been taught are shown, but never as weak."""
    rows = []
    for code, attempts in history.items():
        expected = taught.get(code, pack.skills)
        ordered = in_order(attempts)
        statuses = skill_statuses([a for a in ordered if a.skill_id in expected], pack)
        cells = {
            skill_id: {"mastery": round(s.mastery, 2), "attempts": s.attempts,
                       "status": statuses[skill_id] if skill_id in expected else NOT_TAUGHT}
            for skill_id, s in replay_ordered(ordered).items()
        }
        rows.append({"learner": code, "skills": cells})  # a skill that is absent was never tried
    skills = [{"id": s.id, "subject": s.subject, "name": s.name.model_dump()} for s in pack.skills.values()]
    return {"skills": skills, "rows": rows}


def groups(history: History, pack: Pack, taught: Taught = {}) -> list[Group]:
    """Children who share a root cause, at most six together, largest need first.
    A child can be in one maths group and one reading group."""
    found: dict[str, dict[str, tuple[str, str | None]]] = {}
    for code, attempts in history.items():
        for subject in ("maths", "reading"):
            result = diagnose(attempts, pack, subject, taught.get(code))
            if result.status in FOUND:
                members = found.setdefault(result.root_skill, {})
                if members.get(code, ("",))[0] != STRONG:
                    members[code] = (result.status, result.misconception)

    result = []
    for root in sorted(found, key=lambda r: (-len(found[r]), pack.order[r])):
        members = found[root]
        codes = sorted(members)
        for start in range(0, len(codes), MAX_GROUP):
            part = codes[start : start + MAX_GROUP]
            patterns = Counter(members[c][1] for c in part if members[c][1])
            shared = min(patterns, key=lambda m: (-patterns[m], m), default=None)
            if shared and len(_askable(shared, pack, _taught_to_all(part, pack, taught))) < QUESTIONS_IN_PLAN:
                shared = None  # the plan could not show it without a topic that is new to one of them
            result.append(
                Group(
                    root_skill=root,
                    learners=tuple(part),
                    strong_evidence=tuple(c for c in part if members[c][0] == STRONG),
                    misconception=shared if 2 * patterns[shared] >= len(part) else None,
                )
            )
    return result


def _taught_to_all(codes: Iterable[str], pack: Pack, taught: Taught) -> Set[str]:
    return frozenset(pack.skills).intersection(*(taught.get(code, pack.skills) for code in codes))


def may_be_guessing(history: History, pack: Pack, taught: Taught = {}) -> list[str]:
    """Children whose answers look random. They need a talk with the teacher, not a group."""
    return sorted(
        code for code, attempts in history.items()
        if any(diagnose(attempts, pack, s, taught.get(code)).status == GUESSING for s in ("maths", "reading"))
    )


def group_view(group: Group, pack: Pack) -> dict:
    pattern = pack.misconceptions[group.misconception].name.model_dump() if group.misconception else None
    names = {"root_skill_name": pack.skills[group.root_skill].name.model_dump(), "misconception_name": pattern}
    return asdict(group) | names


def plan(history: History, pack: Pack, now: datetime, taught: Taught = {}) -> dict:
    """A 15-minute plan for the first group. The other groups wait for the following days."""
    all_groups, guessing = groups(history, pack, taught), may_be_guessing(history, pack, taught)
    day = next_school_day(now)
    if not all_groups:
        return {"date": day.isoformat(), "group": None, "steps": [], "waiting": [],
                "may_be_guessing": guessing, "note": {
            "mr": "अजून गट करण्याइतका पुरावा नाही. मुलांना आणखी प्रश्न सोडवू द्या.",
            "en": "Not enough evidence to form a group yet. Let the children answer more questions.",
        }}
    first, rest = all_groups[0], all_groups[1:]
    return {
        "date": day.isoformat(),
        "group": group_view(first, pack),
        "steps": _steps(first, pack, _taught_to_all(first.learners, pack, taught)),
        "waiting": [group_view(g, pack) for g in rest],
        "may_be_guessing": guessing,
        "note": {
            "mr": "हा मसुदा आहे. वर्ग तुम्ही ओळखता, गरजेनुसार बदला.",
            "en": "This is a draft. You know your class, so change it as needed.",
        },
    }


def next_school_day(now: datetime) -> date:
    """Tomorrow in India, skipping Sunday. School holidays are not known to the system."""
    day = now.astimezone(INDIA).date() + timedelta(days=1)
    return day + timedelta(days=1) if day.weekday() == 6 else day


def _steps(group: Group, pack: Pack, taught: Set[str]) -> list[dict]:
    card = pack.cards[group.root_skill]
    codes = ", ".join(group.learners)
    example, *checks = _questions(group, pack, taught)
    if group.misconception:
        wrong = next(o for o in example.options if o.misconception == group.misconception)
        show = (
            f"फळ्यावर लिहा: {example.prompt.mr} कोणीतरी ‘{wrong.text}’ असे उत्तर दिले. विचारा: ‘हे उत्तर कसे आले असेल?’"
            " कोणत्याही मुलाचे नाव घेऊ नका.",
            f"Write on the board: {example.prompt.en} Someone answered '{wrong.text_en or to_ascii(wrong.text)}'."
            " Ask: 'How might they have got this?' Do not name any child.",
        )
    else:
        show = (
            f"फळ्यावर लिहा: {example.prompt.mr} मुलांना त्यांची पद्धत सांगू द्या.",
            f"Write on the board: {example.prompt.en} Let the children explain their method.",
        )
    both_right = (
        " दोन्ही प्रश्नांत तीच चूक पुन्हा दिसू शकते. दोन्ही बरोबर आले तर पुढच्या पायरीकडे जा.",
        " Both questions can show the same mistake again. If both are right, move to the next step.",
    ) if group.misconception else (
        " उत्तर कसे काढले ते विचारा. दोन्ही बरोबर आणि पद्धत योग्य असेल तर पुढच्या पायरीकडे जा.",
        " Ask how they got each answer. If both are right and the method is sound, move to the next step.",
    )
    return [
        _step(2, f"या मुलांना जवळ बसवा: {codes}. बाकीची मुले जोडीने वाचन किंवा सराव करतील.",
              f"Seat these children near you: {codes}. The others read or practise in pairs."),
        _step(3, *show),
        _step(7, card.activity.mr, card.activity.en),
        _step(3, f"प्रत्येकाला एकट्याने सोडवू द्या: (१) {checks[0].prompt.mr} (२) {checks[1].prompt.mr}{both_right[0]}",
              f"Each child solves alone: (1) {checks[0].prompt.en} (2) {checks[1].prompt.en}{both_right[1]}"),
    ]


def _step(minutes: int, mr: str, en: str) -> dict:
    return {"minutes": minutes, "mr": mr, "en": en}


def _askable(misconception: str, pack: Pack, taught: Collection[str]) -> list[Item]:
    return [i for i in pack.revealing[misconception] if i.skill in taught]


def _questions(group: Group, pack: Pack, taught: Set[str] | None = None) -> list[Item]:
    """One question for the board and two for the check. If the group shares a mistake, all three can
    reveal it (groups() makes sure of that): from the root skill first, then the nearest skill."""
    if group.misconception is None:
        return pack.items_for(group.root_skill)[:QUESTIONS_IN_PLAN]
    revealing = _askable(group.misconception, pack, pack.skills if taught is None else taught)
    distance = lambda i: abs(pack.order[i.skill] - pack.order[group.root_skill])  # noqa: E731
    return sorted(revealing, key=distance)[:QUESTIONS_IN_PLAN]


def quiet_learners(history: History, now: datetime) -> list[dict]:
    """Children with no answer in the last seven days, longest silence first."""
    cutoff = utc_text(now - QUIET_AFTER)
    last = {code: max((a.occurred_at for a in attempts), default=None) for code, attempts in history.items()}
    quiet = [{"learner": code, "last_answer_at": at} for code, at in last.items() if at is None or at < cutoff]
    return sorted(quiet, key=lambda q: (q["last_answer_at"] or "", q["learner"]))
