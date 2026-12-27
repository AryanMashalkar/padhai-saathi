"""Offline sync: accept attempt events from a device in any order, any number of times.

Each event is judged on its own, so one bad event never blocks the rest of a batch. All accepted
events are saved in one transaction: if the laptop loses power, the device simply sends again.

The tablet numbers its answers 1, 2, 3 ... in `sequence`. That number, not the clock, decides the order of
one tablet's answers, so the result does not depend on how they were split into batches.
"""
import re
import sqlite3
from datetime import datetime, timedelta, timezone
from uuid import UUID

from .content import Pack
from .db import learners, transaction, utc_text
from .registry import Caller

MAX_BATCH = 200
TEXT_FIELDS = {"event_id", "learner_code", "item_id", "chosen_option", "occurred_at"}
MAX_SEQUENCE = 2**53  # the largest whole number every JSON reader keeps exact
EARLIEST = datetime(2025, 1, 1, tzinfo=timezone.utc)  # a tablet with a dead battery says 1970
CLOCK_TOLERANCE = timedelta(minutes=10)
CLOCK_STEP = timedelta(minutes=5)
# Rejected events the device should keep and send again later. Others can never succeed.
RETRY_LATER = {"consent_missing", "clock_in_future"}


class Rejected(Exception):
    """Carries the reason code sent back to the device."""


def sync_events(
    connection: sqlite3.Connection, pack: Pack, caller: Caller, events: list, now: datetime,
    sent_at: datetime | None = None,
) -> list[dict]:
    """Return one result per event, in the order they were sent. `sent_at` is the tablet's own clock
    at the moment of sending: it shows how wrong that clock is."""
    results = []
    clock_error = _clock_error(sent_at, now)
    with transaction(connection):
        consented = learners(connection, caller.class_id)
        for index, event in enumerate(events):
            result = {"index": index, "event_id": _event_id_or_none(event)}
            try:
                result["status"] = _save(connection, pack, caller, consented, event, now, clock_error)
            except Rejected as error:
                reason = str(error)
                result |= {"status": "rejected", "reason": reason, "retry": reason in RETRY_LATER}
            results.append(result)
    return results


def _save(
    connection, pack: Pack, caller: Caller, consented: dict[str, bool], event, now: datetime, clock_error: timedelta
) -> str:
    event_id = _event_id_or_none(event)
    # Extra fields are refused: a device must not send names, nor its own view of what is correct.
    if event_id is None or set(event) != TEXT_FIELDS | {"sequence"}:
        raise Rejected("malformed")
    if not all(isinstance(event[field], str) for field in TEXT_FIELDS) or not _is_sequence(event["sequence"]):
        raise Rejected("malformed")
    learner_code = event["learner_code"]
    if learner_code not in consented:  # the same answer for "other class", "erased" and "never existed"
        raise Rejected("unknown_learner")
    if not consented[learner_code]:
        raise Rejected("consent_missing")
    tablet_time = _read_time(event["occurred_at"])

    # Before anything else is judged: a saved answer stays saved, even if its question has since left the pack.
    sent = (learner_code, event["item_id"], event["chosen_option"], event["sequence"], utc_text(tablet_time))
    saved = connection.execute(
        "SELECT learner_code, item_id, chosen_option, COALESCE(sequence, ?), COALESCE(tablet_time, occurred_at) FROM attempts"
        " WHERE class_id = ? AND event_id = ?",
        (event["sequence"], caller.class_id, event_id),
    ).fetchone()
    if saved:
        if tuple(saved) != sent:
            raise Rejected("event_id_conflict")
        return "duplicate"

    item = pack.items.get(event["item_id"])
    if item is None:
        raise Rejected("unknown_item")
    option = item.option(event["chosen_option"])
    if option is None:
        raise Rejected("unknown_option")
    connection.execute(
        "INSERT INTO attempts (class_id, event_id, learner_code, device_id, item_id, skill_id, chosen_option,"
        " is_correct, misconception_id, occurred_at, received_at, tablet_time, sequence)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            caller.class_id,
            event_id,
            learner_code,
            caller.token_id,
            item.id,
            item.skill,
            option.id,
            option.id == item.answer,  # the server decides what is correct
            option.misconception,
            _true_time(tablet_time, clock_error, now),
            utc_text(now),
            utc_text(tablet_time),
            event["sequence"],
        ),
    )
    return "accepted"


def _is_sequence(value) -> bool:
    return type(value) is int and 1 <= value <= MAX_SEQUENCE  # type, because True counts as an int


def _event_id_or_none(event) -> str | None:
    value = event.get("event_id") if isinstance(event, dict) else None
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", value):
        return None
    return str(UUID(value))


def _read_time(text: str) -> datetime:
    try:
        moment = datetime.fromisoformat(text)
        if moment.tzinfo is None:
            raise Rejected("malformed")
        return moment.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        raise Rejected("malformed") from None


def _clock_error(sent_at: datetime | None, now: datetime) -> timedelta:
    """How far the tablet's clock is ahead (or behind, if negative). Small errors are ignored, and large
    ones are rounded, so that a slow network cannot give two batches a different correction."""
    if sent_at is None or abs(sent_at - now) <= CLOCK_TOLERANCE:
        return timedelta(0)
    return round((sent_at - now) / CLOCK_STEP) * CLOCK_STEP


def _true_time(tablet_time: datetime, clock_error: timedelta, now: datetime) -> str:
    try:
        moment = tablet_time - clock_error
    except OverflowError:
        raise Rejected("clock_not_set") from None
    if moment < EARLIEST:
        raise Rejected("clock_not_set")
    if moment > now + CLOCK_TOLERANCE:
        raise Rejected("clock_in_future")
    return utc_text(moment)
