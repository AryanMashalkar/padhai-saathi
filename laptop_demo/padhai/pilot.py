"""Pilot measurement: did scores rise between two fixed forms? The statistics are pure functions.

Only children with BOTH scores are compared. The report always says how many were lost and warns when
there is no comparison group, because children also improve with ordinary teaching and time.
"""
import json
import math
import sqlite3
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime
from statistics import mean, stdev, variance

from .content import Pack
from .db import utc_text

SMALL_SAMPLE = 30
SHORT_GAP_DAYS = 14  # sooner than this, children may simply remember the first form
# Two-sided 95% critical values of Student's t, by degrees of freedom.
_T95 = dict(enumerate(
    [12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131,
     2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042],
    start=1,
)) | {40: 2.021, 60: 2.000, 120: 1.980}


class SubmissionError(Exception):
    """Carries the reason code for the caller."""


@dataclass(frozen=True)
class Score:
    learner: str
    arm: str | None
    phase: str
    percent: float
    day: str | None = None  # the date the form was received, YYYY-MM-DD
    after_practice: bool = False  # a pre form that came later than some practice answer


def submit(
    connection: sqlite3.Connection, pack: Pack, learner_code: str, phase: str, answers: dict[str, str | None],
    now: datetime,
) -> str:
    """Mark a form on the server and save it once. A blank answer (null) scores zero."""
    form = pack.forms[phase]
    if set(answers) != {item.id for item in form.items}:
        raise SubmissionError("answers_do_not_match_form")
    saved = _saved(connection, learner_code)
    if phase == "post" and "pre" not in saved:
        raise SubmissionError("pre_form_missing")  # a "pre" score taken afterwards would mean nothing
    if phase == "post" and saved["pre"]["form_id"] != pack.forms["pre"].id:
        raise SubmissionError("forms_changed_since_pre")
    if phase == "pre" and "pre" not in saved and _has_practised(connection, learner_code):
        raise SubmissionError("practice_already_started")
    right = sum(answers[item.id] == item.answer for item in form.items)
    text = json.dumps(answers, sort_keys=True)
    cursor = connection.execute(
        "INSERT OR IGNORE INTO pilot_submissions VALUES (?, ?, ?, ?, ?, ?)",
        (learner_code, phase, form.id, text, 100 * right / len(form.items), utc_text(now)),
    )
    if cursor.rowcount == 1:
        return "accepted"
    if _saved(connection, learner_code)[phase]["answers"] != text:
        raise SubmissionError("already_submitted")
    return "duplicate"


def _saved(connection: sqlite3.Connection, learner_code: str) -> dict[str, sqlite3.Row]:
    """Phase -> the form already saved for this child."""
    rows = connection.execute("SELECT * FROM pilot_submissions WHERE learner_code = ?", (learner_code,))
    return {row["phase"]: row for row in rows}


def _has_practised(connection: sqlite3.Connection, learner_code: str) -> bool:
    query = "SELECT 1 FROM attempts WHERE learner_code = ? LIMIT 1"
    return connection.execute(query, (learner_code,)).fetchone() is not None


def load_scores(connection: sqlite3.Connection, class_id: str | None = None) -> list[Score]:
    """Scores of one class, or of every class when no class is given (admin only)."""
    rows = connection.execute(
        "SELECT learner_code, pilot_arm, phase, score_percent, substr(received_at, 1, 10),"
        # submit() refuses a late pre form, but a tablet can deliver older practice answers after it
        " phase = 'pre' AND EXISTS (SELECT 1 FROM attempts a WHERE a.learner_code = pilot_submissions.learner_code"
        " AND a.occurred_at < pilot_submissions.received_at) FROM pilot_submissions"
        " JOIN learners USING (learner_code) WHERE ? IS NULL OR class_id = ?",
        (class_id, class_id),
    )
    return [Score(*row) for row in rows]


def report(scores: Iterable[Score]) -> dict:
    """Children without an arm count as the programme arm."""
    scores = list(scores)
    programme = [s for s in scores if s.arm != "comparison"]
    comparison = [s for s in scores if s.arm == "comparison"]
    result = {
        "programme": _arm(programme),
        "comparison": _arm(comparison) if comparison else None,
        "difference_in_gain": _difference(_gains(programme), _gains(comparison)),
        "warnings": [],
    }
    warn = result["warnings"].append
    if result["difference_in_gain"] is None:
        warn("No usable comparison group: this gain does NOT show that Padhai Saathi caused it.")
    else:
        warn("Children were not necessarily assigned at random, so the groups may differ in other ways.")
    if result["programme"]["matched_pairs"] < SMALL_SAMPLE:
        warn(f"Fewer than {SMALL_SAMPLE} matched pairs: treat this as a trial of the method, not proof.")
    if result["programme"]["missing_post"] or (comparison and result["comparison"]["missing_post"]):
        warn("Some children have no post score. If weaker children left, the gain looks too large.")
    if any(_gains(arm) and _equal(_gains(arm)) for arm in (programme, comparison)):
        warn("Every child in a group gained exactly the same, so no honest interval can be given.")
    late = sum(s.after_practice for s in scores)
    if late:
        warn(f"{late} pre form(s) came after the child had already practised, so their gain may look too small.")
    gaps = _gaps(scores)
    if gaps and min(gaps) < SHORT_GAP_DAYS:
        warn(f"Some children took the post form only {min(gaps)} day(s) after the pre form (under {SHORT_GAP_DAYS}):"
             " they may remember it.")
    if result["programme"]["matched_pairs"]:
        warn("Children in one class share a teacher and are not independent. The true uncertainty is larger than"
             " the interval shown.")
    warn("The pre and post forms cover the same skills but have not been tested for equal difficulty.")
    return result


def _pairs(scores: list[Score]) -> list[tuple[float, float]]:
    by_phase = {phase: {s.learner: s.percent for s in scores if s.phase == phase} for phase in ("pre", "post")}
    both = sorted(by_phase["pre"].keys() & by_phase["post"].keys())
    return [(by_phase["pre"][code], by_phase["post"][code]) for code in both]


def _gains(scores: list[Score]) -> list[float]:
    return [post - pre for pre, post in _pairs(scores)]


def _gaps(scores: list[Score]) -> list[int]:
    """Days between the two forms, for each child who took both."""
    days = {(s.learner, s.phase): date.fromisoformat(s.day) for s in scores if s.day}
    return [(day - days[learner, "pre"]).days for (learner, phase), day in days.items()
            if phase == "post" and (learner, "pre") in days]


def _equal(gains: list[float]) -> bool:
    """No spread at all. Rounding hides differences that exist only in floating point."""
    return len({_round(g) for g in gains}) == 1


def _arm(scores: list[Score]) -> dict:
    pairs, gains = _pairs(scores), _gains(scores)
    pre_count = sum(s.phase == "pre" for s in scores)
    post_count = sum(s.phase == "post" for s in scores)
    n = len(pairs)
    return {
        "matched_pairs": n,
        "missing_post": pre_count - n,  # attrition
        "missing_pre": post_count - n,
        "mean_pre_percent": _round(mean(p[0] for p in pairs)) if n else None,
        "mean_post_percent": _round(mean(p[1] for p in pairs)) if n else None,
        "mean_gain_points": _round(mean(gains)) if n else None,
        "gain_ci95_points": _interval(mean(gains), stdev(gains) / math.sqrt(n), n - 1) if n > 1 and not _equal(gains) else None,
        "effect_size_d_av": _effect_size(pairs) if n > 1 else None,
    }


def _effect_size(pairs: list[tuple[float, float]]) -> float | None:
    """Cohen's d_av: mean gain divided by the average spread of the pre and post scores."""
    spread = (stdev(p[0] for p in pairs) + stdev(p[1] for p in pairs)) / 2
    return _round(mean(post - pre for pre, post in pairs) / spread) if spread else None


def _difference(programme: list[float], comparison: list[float]) -> dict | None:
    """Programme gain minus comparison gain, with Welch's 95% interval."""
    if len(programme) < 2 or len(comparison) < 2:
        return None
    if _equal(programme) or _equal(comparison):
        return {"points": _round(mean(programme) - mean(comparison)), "ci95_points": None}
    a, b = variance(programme) / len(programme), variance(comparison) / len(comparison)
    difference = mean(programme) - mean(comparison)
    freedom = int((a + b) ** 2 / (a**2 / (len(programme) - 1) + b**2 / (len(comparison) - 1)))
    return {"points": _round(difference), "ci95_points": _interval(difference, math.sqrt(a + b), freedom)}


def _interval(centre: float, standard_error: float, freedom: int) -> list[float]:
    # Between table rows, use the row below: the interval is then slightly too wide, never too narrow.
    t = _T95[max(df for df in _T95 if df <= freedom)]
    return [_round(centre - t * standard_error), _round(centre + t * standard_error)]


def _round(value: float) -> float:
    return round(value, 2)
