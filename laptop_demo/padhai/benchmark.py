"""How often is the diagnosis right? Measured on SYNTHETIC children: python -m padhai.benchmark

No real child is involved. Every pretend child has a known truth, so an answer can be marked right or
wrong. This tests our rules against our own assumptions about how children answer. It is NOT evidence
that the diagnosis is right for real children.

Two kinds of pretend children are used. "plain" ones answer the way the learner model expects. "messy" ones
do not: they have favourite letters, get tired, half-know things and show a habit only two times in three.
The rules were chosen on tuning seeds, looking at both kinds. The default prints the held-out seeds.

For comparison it also marks three simple rules on the same answers, and our diagnosis when the questions
come in a fixed order instead of the order next_item.py chooses.
"""
import argparse
import random
import sys
from collections import Counter
from collections.abc import Callable, Collection, Set
from datetime import datetime, timedelta, timezone
from uuid import UUID

from .content import Item, Pack, load_pack
from .db import utc_text
from .diagnosis import ENOUGH_ANSWERS, FOUND, GUESSING, STRONG, Diagnosis, diagnose, looks_like_guessing
from .learner import MIN_ATTEMPTS, Attempt, in_order, replay
from .next_item import choose_next

SEEDS = {"tuning": 1, "held-out": 2026}
QUESTIONS = (8, 12, 15, 20, 30)
# Topics that come late in the school year: an on-track child may not have been taught them yet.
LATE_TOPICS = {3: ("m_division",), 4: ("m_fraction", "m_word_problem")}
START = datetime(2026, 1, 1, tzinfo=timezone.utc)
Answer = Callable[[Item, int, random.Random], str]  # item, question number -> option id


def wrong_option(item: Item, rng: random.Random) -> str:
    return rng.choice([o.id for o in item.options if o.id != item.answer])


def knows(slip: float, tired: float = 0.0) -> Answer:
    """Knows everything; slips now and then, more often as the session goes on."""
    return lambda item, n, rng: wrong_option(item, rng) if rng.random() < slip + tired * n else item.answer


def guesses(favourite: float = 0.0) -> Answer:
    """Picks at random, or always leans towards the letter 'b'."""
    return lambda item, n, rng: "b" if rng.random() < favourite else rng.choice("abcd")


def lacks(skill_id: str, pack: Pack, right_anyway: float, otherwise: Answer) -> Answer:
    """Cannot do one skill, nor anything that builds on it."""
    broken = {s for s in pack.skills if skill_id in pack.up_to[s]}

    def answer(item, n, rng):
        if item.skill not in broken:
            return otherwise(item, n, rng)
        return item.answer if rng.random() < right_anyway else wrong_option(item, rng)

    return answer


def on_track(taught: Set[str], slip: float) -> Answer:
    """Knows everything taught so far and can only guess at the rest."""
    return lambda item, n, rng: (knows(slip) if item.skill in taught else guesses())(item, n, rng)


def habit(misconception: str, shown: float, otherwise: Answer) -> Answer:
    """Falls for one misconception whenever a question offers it, most of the time."""
    def answer(item, n, rng):
        trap = next((o.id for o in item.options if o.misconception == misconception), None)
        return trap if trap and rng.random() < shown else otherwise(item, n, rng)

    return answer


def children(kind: str, pack: Pack) -> dict[str, list[tuple[str | None, str, Answer]]]:
    """Group -> (truth, subject, how the child answers)."""
    plain = kind == "plain"
    steady = knows(0.10) if plain else knows(0.08, tired=0.005)
    slips = knows(0.20) if plain else knows(0.15, tired=0.01)
    guesser = guesses() if plain else guesses(favourite=0.4)
    return {
        "gap": [
            (s.id, s.subject, lacks(s.id, pack, 0.25 if plain else 0.35, steady)) for s in pack.skills.values()
        ],
        "habit": [
            (m.id, _subject(m.id, pack), habit(m.id, 0.85 if plain else 0.65, steady))
            for m in pack.misconceptions.values()
        ],
        "guesser": [(None, "maths", guesser), (None, "reading", guesser)],
        "strong": [(None, "maths", steady), (None, "reading", steady)],
        "slips": [(None, "maths", slips), (None, "reading", slips)],
    }


def _subject(misconception: str, pack: Pack) -> str:
    """The subject of the questions that offer it."""
    return pack.skills[pack.revealing[misconception][0].skill].subject


def lowest_score(history: list[Attempt]) -> str | None:
    """The simple baseline: the skill with the lowest share of right answers, if any was wrong."""
    states = {s: v for s, v in replay(history).items() if v.attempts >= MIN_ATTEMPTS and v.correct < v.attempts}
    return min(states, key=lambda s: (states[s].correct / states[s].attempts, -states[s].attempts), default=None)


def earliest_weak(history: list[Attempt], pack: Pack) -> str | None:
    """A fairer simple rule: the first skill in learning order with two wrong answers and at most half right."""
    weak = [s for s, v in replay(history).items() if v.attempts - v.correct >= 2 and 2 * v.correct <= v.attempts]
    return min(weak, key=pack.order.get, default=None)


def earliest_weak_checked(history: list[Attempt], pack: Pack) -> str | None:
    """The same rule, but silent when the answers look like guessing (our own check)."""
    guessing = len(history) >= ENOUGH_ANSWERS and looks_like_guessing(in_order(history))
    return None if guessing else earliest_weak(history, pack)


Ask = Callable[[list[Attempt], Pack, int, str, Collection[str]], Item]


def our_order(history: list[Attempt], pack: Pack, grade: int, subject: str, not_yet: Collection[str]) -> Item:
    return choose_next(history, pack, grade, subject, not_yet).item


def fixed_order(history: list[Attempt], pack: Pack, grade: int, subject: str, not_yet: Collection[str]) -> Item:
    """What a worksheet does: one question on each skill in turn, whatever the child answers."""
    taught = pack.taught(grade, not_yet)
    skills = [s.id for s in pack.skills.values() if s.subject == subject and s.id in taught]
    turn, place = divmod(len(history), len(skills))
    items = pack.items_for(skills[place])
    return items[turn % len(items)]


def play(
    answer: Answer, subject: str, grade: int, pack: Pack, rng: random.Random,
    not_yet: Collection[str] = (), ask: Ask = our_order,
) -> list[Attempt]:
    """The child answers whatever is asked next."""
    history: list[Attempt] = []
    for n in range(max(QUESTIONS)):
        item = ask(history, pack, grade, subject, not_yet)
        option = item.option(answer(item, n, rng))
        history.append(Attempt(
            str(UUID(int=n + 1)), item.id, item.skill, option.id == item.answer, option.misconception,
            utc_text(START + timedelta(minutes=n)),
        ))
    return history


def _possible(group: str, truth: str | None, taught: Set[str], pack: Pack) -> bool:
    """A child can only have a gap, or show a habit, in something their class has been taught."""
    if group == "habit":
        return any(item.skill in taught for item in pack.revealing[truth])
    return truth is None or truth in taught


def run(kind: str, seed: int, per_group: int, pack: Pack) -> dict[int, Counter]:
    """Counts for each number of questions."""
    rng = random.Random(f"{kind}-{seed}")
    counts = {n: Counter() for n in QUESTIONS}

    def test(group, truth, subject, answer, grade, not_yet=(), ask=our_order):
        history, taught = play(answer, subject, grade, pack, rng, not_yet, ask), pack.taught(grade, not_yet)
        for n in QUESTIONS:
            _mark(counts[n], group, truth, history[:n], diagnose(history[:n], pack, subject, taught), pack)

    for group, variants in children(kind, pack).items():
        for grade in (3, 4, 5):
            fitting = [v for v in variants if _possible(group, v[0], pack.taught(grade), pack)]
            for number in range(per_group // 3):
                truth, subject, answer = fitting[number % len(fitting)]
                test(group, truth, subject, answer, grade)
                if group == "gap":
                    test("gap, fixed order", truth, subject, answer, grade, ask=fixed_order)
    slip = 0.05 if kind == "plain" else 0.10
    for number in range(per_group):
        grade = 3 + number % 2
        child = on_track(pack.taught(grade, LATE_TOPICS[grade]), slip)
        test("on track, marked", None, "maths", child, grade, LATE_TOPICS[grade])
        test("on track, not marked", None, "maths", child, grade)
    return counts


def _mark(
    count: Counter, group: str, truth: str | None, history: list[Attempt], found: Diagnosis, pack: Pack
) -> None:
    named, strong = found.status in FOUND, found.status == STRONG
    count[group, "children"] += 1
    count[group, "root named"] += named
    count[group, "strong"] += strong
    count[group, "misconception"] += found.misconception is not None
    count[group, "guessing"] += found.status == GUESSING
    count[group, "root right"] += named and found.root_skill == truth
    count[group, "strong right"] += strong and found.root_skill == truth
    count[group, "misconception right"] += truth is not None and found.misconception == truth
    simple = {
        "lowest": lowest_score(history),
        "earliest": earliest_weak(history, pack),
        "earliest checked": earliest_weak_checked(history, pack),
    }
    for rule, skill in simple.items():
        count[group, f"{rule} named"] += skill is not None
        count[group, f"{rule} right"] += skill is not None and skill == truth


ROWS = [  # label, (group, count), (group, count) it is a share of
    ("One missing skill: exact root named", ("gap", "root right"), ("gap", "children")),
    ("   simple rule: lowest score", ("gap", "lowest right"), ("gap", "children")),
    ("   simple rule: earliest weak", ("gap", "earliest right"), ("gap", "children")),
    ("   earliest weak + our guessing check", ("gap", "earliest checked right"), ("gap", "children")),
    ("   ours, questions in a fixed order", ("gap, fixed order", "root right"), ("gap, fixed order", "children")),
    ("   earliest weak, fixed order", ("gap, fixed order", "earliest right"), ("gap, fixed order", "children")),
    ("   when a root is named, it is right", ("gap", "root right"), ("gap", "root named")),
    ("   reaches 'strong evidence'", ("gap", "strong"), ("gap", "children")),
    ("   when 'strong evidence', it is right", ("gap", "strong right"), ("gap", "strong")),
    ("   wrongly told 'may be guessing'", ("gap", "guessing"), ("gap", "children")),
    ("   a misconception is wrongly named", ("gap", "misconception"), ("gap", "children")),
    ("One misconception: named correctly", ("habit", "misconception right"), ("habit", "children")),
    ("   when one is named, it is right", ("habit", "misconception right"), ("habit", "misconception")),
    ("Random guesser: any root named", ("guesser", "root named"), ("guesser", "children")),
    ("   'strong evidence' (false)", ("guesser", "strong"), ("guesser", "children")),
    ("   a misconception named (false)", ("guesser", "misconception"), ("guesser", "children")),
    ("   told 'may be guessing'", ("guesser", "guessing"), ("guesser", "children")),
    ("   simple rule: earliest weak", ("guesser", "earliest named"), ("guesser", "children")),
    ("   earliest weak + our guessing check", ("guesser", "earliest checked named"), ("guesser", "children")),
    ("Strong child: any root named (false)", ("strong", "root named"), ("strong", "children")),
    ("   'strong evidence' (false)", ("strong", "strong"), ("strong", "children")),
    ("   simple rule: lowest score", ("strong", "lowest named"), ("strong", "children")),
    ("   simple rule: earliest weak", ("strong", "earliest named"), ("strong", "children")),
    ("Careless child: any root named (false)", ("slips", "root named"), ("slips", "children")),
    ("   'strong evidence' (false)", ("slips", "strong"), ("slips", "children")),
    ("   simple rule: earliest weak", ("slips", "earliest named"), ("slips", "children")),
    ("On track, late topics marked: root named", ("on track, marked", "root named"), ("on track, marked", "children")),
    ("   'strong evidence' (false)", ("on track, marked", "strong"), ("on track, marked", "children")),
    ("On track, topics NOT marked: root named", ("on track, not marked", "root named"),
     ("on track, not marked", "children")),
]


def table(counts: dict[int, Counter]) -> str:
    lines = [f"{'percent of children, after N questions':42}" + "".join(f"{n:>6}" for n in QUESTIONS)]
    for label, part, whole in ROWS:
        cells = (f"{100 * c[part] / c[whole]:6.0f}" if c[whole] else "     -" for c in counts.values())
        lines.append(f"{label:42}" + "".join(cells))
    return "\n".join(lines)


def main(arguments: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m padhai.benchmark")
    parser.add_argument("--seeds", choices=SEEDS, default="held-out")
    parser.add_argument("--children", type=int, default=360, help="children in each group")
    options = parser.parse_args(arguments)
    pack = load_pack()
    print("SYNTHETIC CHILDREN. Not pilot data, and not evidence about real children.")
    print(f"Seeds: {options.seeds}. {options.children} pretend children in each group, Classes 3 to 5.")
    for kind in ("plain", "messy"):
        print(f"\n{kind.upper()} CHILDREN\n{table(run(kind, SEEDS[options.seeds], options.children, pack))}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
