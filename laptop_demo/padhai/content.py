"""Load and validate the content pack. A pack with any error is refused."""
import json
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from functools import cached_property
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError

from .expressions import evaluate, printed_sum, read_number

CONTENT_DIR = Path(__file__).resolve().parent.parent / "content"
FILES = ("pack", "skills", "misconceptions", "items", "lessons", "forms")
MIN_ITEMS_PER_SKILL = 4
MIN_ITEMS_PER_MISCONCEPTION = 3  # it takes three sightings to name one, and one question twice is weak evidence


class PackError(ValueError):
    """The content pack is not safe to use. The message lists every problem found."""


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Text(_Model):
    mr: str
    en: str


class Skill(_Model):
    id: str
    subject: Literal["maths", "reading"]
    grade: Literal[1, 2, 3, 4, 5]
    name: Text
    prerequisites: tuple[str, ...]


class Misconception(_Model):
    id: str
    root_skill: str  # the skill a child is likely missing when they make this mistake
    name: Text


class Option(_Model):
    id: Literal["a", "b", "c", "d"]
    text: str
    text_en: str | None = None
    misconception: str | None = None
    expression: str | None = None  # how the mistake produces this wrong number


class Item(_Model):
    id: str
    skill: str
    prompt: Text
    options: tuple[Option, ...]
    answer: Literal["a", "b", "c", "d"]
    expression: str | None = None

    def option(self, option_id: str) -> Option | None:
        return next((o for o in self.options if o.id == option_id), None)

    def for_child(self) -> dict:
        """The item without anything that reveals the answer."""
        return {
            "id": self.id,
            "skill": self.skill,
            "prompt": self.prompt.model_dump(),
            "options": [{"id": o.id, "text": o.text} for o in self.options],
        }


class Card(_Model):
    id: str
    skill: str
    title: Text
    body: Text
    activity: Text
    keywords: tuple[str, ...]


class Form(_Model):
    id: str
    phase: Literal["pre", "post"]
    items: tuple[Item, ...]


class PackInfo(_Model):
    pack_id: str
    version: str
    language: Literal["mr"]
    # Only a draft is accepted. Add another value here when a real review process exists.
    review_status: Literal["draft - needs teacher review"]


class _RawPack(_Model):
    pack: PackInfo
    skills: tuple[Skill, ...]
    misconceptions: tuple[Misconception, ...]
    items: tuple[Item, ...]
    lessons: tuple[Card, ...]
    forms: tuple[Form, ...]


@dataclass(frozen=True)
class Pack:
    info: PackInfo
    skills: dict[str, Skill]  # in learning order: prerequisites always come first
    misconceptions: dict[str, Misconception]
    items: dict[str, Item]
    cards: dict[str, Card]  # keyed by skill id
    forms: dict[str, Form]  # keyed by phase

    @cached_property
    def order(self) -> dict[str, int]:
        return {skill_id: index for index, skill_id in enumerate(self.skills)}

    @cached_property
    def up_to(self) -> dict[str, set[str]]:
        """Skill id -> the skill and everything that comes before it."""
        prerequisites = {s.id: s.prerequisites for s in self.skills.values()}
        return {s: {s} | ancestors(s, prerequisites) for s in self.skills}

    def taught(self, grade: int, not_yet: Iterable[str] = ()) -> frozenset[str]:
        """Skills a child of this class should know by now: none above their class, and none that the
        teacher marked as not taught yet or that builds on a marked one."""
        marked = set(not_yet)
        return frozenset(s.id for s in self.skills.values() if s.grade <= grade and not self.up_to[s.id] & marked)

    @cached_property
    def revealing(self) -> dict[str, list[Item]]:
        """Misconception id -> the practice items that offer it as a wrong answer."""
        return {
            m: [i for i in self.items.values() if any(o.misconception == m for o in i.options)]
            for m in self.misconceptions
        }

    def items_for(self, skill_id: str) -> list[Item]:
        return [item for item in self.items.values() if item.skill == skill_id]


def load_pack(directory: Path = CONTENT_DIR) -> Pack:
    raw = {}
    for name in FILES:
        try:
            raw[name] = json.loads((directory / f"{name}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise PackError(f"{name}.json cannot be read: {error}") from error
    return build_pack(raw)


def build_pack(raw: dict) -> Pack:
    try:
        data = _RawPack.model_validate(raw)
    except ValidationError as error:
        raise PackError(str(error)) from error
    errors = _find_errors(data)
    if errors:
        raise PackError("\n".join(errors))
    by_id = {s.id: s for s in data.skills}
    # Learning order: a prerequisite first, then lower grades, then the order in the file.
    ordered: dict[str, Skill] = {}
    waiting = sorted(data.skills, key=lambda s: s.grade)
    while waiting:
        ready = next(s for s in waiting if all(p in ordered for p in s.prerequisites))
        ordered[ready.id] = by_id[ready.id]
        waiting.remove(ready)
    return Pack(
        info=data.pack,
        skills=ordered,
        misconceptions={m.id: m for m in data.misconceptions},
        items={i.id: i for i in data.items},
        cards={c.skill: c for c in data.lessons},
        forms={f.phase: f for f in data.forms},
    )


def ancestors(skill_id: str, prerequisites: dict[str, tuple[str, ...]]) -> set[str]:
    """Every skill that comes before this one, directly or indirectly."""
    found: set[str] = set()
    to_visit = list(prerequisites[skill_id])
    while to_visit:
        current = to_visit.pop()
        if current not in found:
            found.add(current)
            to_visit.extend(prerequisites[current])
    return found


def _find_errors(data: _RawPack) -> list[str]:
    errors = _duplicate_ids(data) + _graph_errors(data)
    if errors:
        return errors  # the checks below need a sound graph
    prerequisites = {s.id: s.prerequisites for s in data.skills}
    subjects = {s.id: s.subject for s in data.skills}
    roots = {m.id: m.root_skill for m in data.misconceptions}

    for misconception in data.misconceptions:
        errors += _text_errors(misconception.id, misconception.name)
        if misconception.root_skill not in prerequisites:
            errors.append(f"{misconception.id}: unknown root skill {misconception.root_skill}")

    for item in [*data.items, *(i for f in data.forms for i in f.items)]:
        if item.skill not in prerequisites:
            errors.append(f"{item.id}: unknown skill {item.skill}")
            continue
        allowed_roots = {item.skill} | ancestors(item.skill, prerequisites)
        errors += _item_errors(item, roots, allowed_roots)
        errors += _maths_errors(item) if subjects[item.skill] == "maths" else _reading_errors(item)

    for misconception in data.misconceptions:
        count = sum(any(o.misconception == misconception.id for o in item.options) for item in data.items)
        if count < MIN_ITEMS_PER_MISCONCEPTION:
            errors.append(f"{misconception.id}: only {count} practice items can reveal it")

    for skill in data.skills:
        errors += _text_errors(skill.id, skill.name)
        count = sum(item.skill == skill.id for item in data.items)
        if count < MIN_ITEMS_PER_SKILL:
            errors.append(f"{skill.id}: has {count} items, needs {MIN_ITEMS_PER_SKILL}")
        if sum(card.skill == skill.id for card in data.lessons) != 1:
            errors.append(f"{skill.id}: needs exactly one lesson card")
        if _uneven(item.answer for item in data.items if item.skill == skill.id):
            errors.append(f"{skill.id}: the right answers are not spread evenly over a, b, c, d")
    for card in data.lessons:
        if card.skill not in prerequisites:
            errors.append(f"{card.id}: unknown skill {card.skill}")
        for text in (card.title, card.body, card.activity):
            errors += _text_errors(card.id, text)
    return errors + _form_errors(data.forms)


def _duplicate_ids(data: _RawPack) -> list[str]:
    form_items = [item for form in data.forms for item in form.items]
    errors = []
    for group in (data.skills, data.misconceptions, data.lessons, data.forms, [*data.items, *form_items]):
        ids = [entry.id for entry in group]
        errors += [f"{i}: id is used more than once" for i in sorted(set(ids)) if ids.count(i) > 1]
    return errors


def _graph_errors(data: _RawPack) -> list[str]:
    graph = {s.id: s.prerequisites for s in data.skills}
    errors = [
        f"{skill}: unknown prerequisite {p}" for skill, ps in graph.items() for p in ps if p not in graph
    ]
    grade = {s.id: s.grade for s in data.skills}
    errors += [
        f"{skill}: prerequisite {p} belongs to a higher class"
        for skill, ps in graph.items() for p in ps if p in graph and grade[p] > grade[skill]
    ]
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as error:
        errors.append(f"skill graph has a cycle: {' -> '.join(error.args[1])}")
    return errors


def _text_errors(owner: str, text: Text) -> list[str]:
    errors = []
    if not re.search(r"[\u0900-\u097F]", text.mr):
        errors.append(f"{owner}: Marathi text is missing")
    if not text.en.strip():
        errors.append(f"{owner}: English gloss is missing")
    return errors


def _item_errors(item: Item, roots: dict[str, str], allowed_roots: set[str]) -> list[str]:
    errors = _text_errors(item.id, item.prompt)
    if [o.id for o in item.options] != ["a", "b", "c", "d"]:
        errors.append(f"{item.id}: options must be a, b, c, d in order")
        return errors
    if len({o.text for o in item.options}) != 4:
        errors.append(f"{item.id}: two options are the same")
    if item.option(item.answer).misconception:
        errors.append(f"{item.id}: the right answer is tagged with a misconception")
    tags = [o.misconception for o in item.options if o.misconception]
    if not tags:
        errors.append(f"{item.id}: no wrong option is tagged with a misconception")
    for tag in tags:
        if tag not in roots:
            errors.append(f"{item.id}: unknown misconception {tag}")
        elif roots[tag] not in allowed_roots:
            errors.append(f"{item.id}: {tag} points to {roots[tag]}, which does not lead to {item.skill}")
    return errors


def _maths_errors(item: Item) -> list[str]:
    if item.expression is None:
        return [f"{item.id}: a maths item needs an expression"]
    try:
        right = evaluate(item.expression)
        values = {o.id: read_number(o.text) for o in item.options}
        printed = printed_sum(item.prompt.mr)
        printed_en = printed_sum(item.prompt.en)
        mistakes = {o.id: evaluate(o.expression) for o in item.options if o.expression}
    except ValueError as error:
        return [f"{item.id}: {error}"]
    errors = []
    if values.get(item.answer) != right:
        errors.append(f"{item.id}: marked answer is not {right}")
    if len(set(values.values())) != 4:
        errors.append(f"{item.id}: two options have the same value")
    if any(p is not None and p != right for p in (printed, printed_en)):
        errors.append(f"{item.id}: the printed sum does not match the expression")
    for option in item.options:
        if option.misconception and option.id not in mistakes:
            errors.append(f"{item.id}/{option.id}: a tagged mistake needs an expression")
        if option.id in mistakes and mistakes[option.id] != values[option.id]:
            errors.append(f"{item.id}/{option.id}: the mistake gives {mistakes[option.id]}, not {option.text}")
    return errors


def _reading_errors(item: Item) -> list[str]:
    return [f"{item.id}/{o.id}: English gloss is missing" for o in item.options if not o.text_en]


def _uneven(answers: Iterable[str]) -> bool:
    """True if always choosing one letter would score better than guessing."""
    counts = Counter(answers)
    return max(counts[letter] for letter in "abcd") - min(counts[letter] for letter in "abcd") > 1


def _form_errors(forms: tuple[Form, ...]) -> list[str]:
    if sorted(f.phase for f in forms) != ["post", "pre"]:
        return ["forms: need exactly one pre form and one post form"]
    if not forms[0].items or [i.skill for i in forms[0].items] != [i.skill for i in forms[1].items]:
        return ["forms: pre and post must cover the same skills in the same order"]
    if [i.answer for i in forms[0].items] != [i.answer for i in forms[1].items]:
        return ["forms: pre and post must have the right answers in the same places"]
    if _uneven(i.answer for i in forms[0].items):
        return ["forms: the right answers are not spread evenly over a, b, c, d"]
    return []
