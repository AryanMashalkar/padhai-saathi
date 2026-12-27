"""SQLite storage. No table has a place for a name, phone number, Aadhaar or free text."""
import sqlite3
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from .learner import Attempt

SCHEMA = """
CREATE TABLE IF NOT EXISTS classes (
    class_id   TEXT PRIMARY KEY,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tokens (
    token_id   TEXT PRIMARY KEY,
    token_hash TEXT NOT NULL UNIQUE,
    class_id   TEXT NOT NULL REFERENCES classes ON DELETE CASCADE,
    role       TEXT NOT NULL CHECK (role IN ('teacher', 'device')),
    expires_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS learners (
    learner_code TEXT PRIMARY KEY,
    class_id     TEXT NOT NULL REFERENCES classes ON DELETE CASCADE,
    grade        INTEGER NOT NULL CHECK (grade BETWEEN 3 AND 5),
    pilot_arm    TEXT CHECK (pilot_arm IN ('programme', 'comparison'))
);
-- Skills the teacher has not taught this class yet. Empty means everything up to the child's class is taught.
CREATE TABLE IF NOT EXISTS not_yet_taught (
    class_id TEXT NOT NULL REFERENCES classes ON DELETE CASCADE,
    skill_id TEXT NOT NULL,
    PRIMARY KEY (class_id, skill_id)
);
CREATE TABLE IF NOT EXISTS consents (
    learner_code   TEXT PRIMARY KEY REFERENCES learners ON DELETE CASCADE,
    guardian       TEXT NOT NULL,
    method         TEXT NOT NULL,
    notice_version TEXT NOT NULL,
    recorded_by    TEXT NOT NULL,
    recorded_at    TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS attempts (
    class_id         TEXT NOT NULL,
    event_id         TEXT NOT NULL,
    learner_code     TEXT NOT NULL REFERENCES learners ON DELETE CASCADE,
    device_id        TEXT NOT NULL,
    item_id          TEXT NOT NULL,
    skill_id         TEXT NOT NULL,
    chosen_option    TEXT NOT NULL,
    is_correct       INTEGER NOT NULL,
    misconception_id TEXT,
    occurred_at      TEXT NOT NULL,
    received_at      TEXT NOT NULL,
    tablet_time      TEXT,  -- as the tablet sent it, before any clock correction
    sequence         INTEGER,  -- the tablet's own count of its answers; empty in rows from older versions
    PRIMARY KEY (class_id, event_id)
);
CREATE INDEX IF NOT EXISTS attempts_by_learner ON attempts (learner_code);
CREATE TABLE IF NOT EXISTS pilot_submissions (
    learner_code  TEXT NOT NULL REFERENCES learners ON DELETE CASCADE,
    phase         TEXT NOT NULL CHECK (phase IN ('pre', 'post')),
    form_id       TEXT NOT NULL,
    answers       TEXT NOT NULL,
    score_percent REAL NOT NULL,
    received_at   TEXT NOT NULL,
    PRIMARY KEY (learner_code, phase)
);
-- Proof that erasure happened. It never says who was erased.
CREATE TABLE IF NOT EXISTS erasures (
    class_id  TEXT NOT NULL,
    erased_on TEXT NOT NULL,
    erased_by TEXT NOT NULL CHECK (erased_by IN ('teacher', 'admin'))
);
-- Attempts are append-only. The only way to remove one is to erase the learner.
CREATE TRIGGER IF NOT EXISTS attempts_never_change BEFORE UPDATE ON attempts
BEGIN SELECT RAISE(ABORT, 'attempts are append-only'); END;
CREATE TRIGGER IF NOT EXISTS attempts_only_erased_with_learner BEFORE DELETE ON attempts
WHEN EXISTS (SELECT 1 FROM learners WHERE learner_code = OLD.learner_code)
BEGIN SELECT RAISE(ABORT, 'attempts are append-only'); END;
"""


BUSY_SECONDS = 10  # wait this long for another connection's lock before giving up
CLEAR_LOG_SECONDS = 1


def connect(path: Path | str) -> sqlite3.Connection:
    # FastAPI may run one request on two worker threads, one after the other, never at once.
    connection = sqlite3.connect(path, timeout=BUSY_SECONDS, isolation_level=None, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA secure_delete = ON")  # overwrite erased rows with zeros
    return connection


def create_schema(path: Path | str) -> None:
    connection = connect(path)
    try:
        # Write-ahead log: teachers can read while tablets write. The setting is saved in the file.
        connection.execute("PRAGMA journal_mode = WAL")
        connection.executescript(SCHEMA)
        columns = {row["name"] for row in connection.execute("PRAGMA table_info(attempts)")}
        for column, kind in (("tablet_time", "TEXT"), ("sequence", "INTEGER")):
            if column not in columns:  # a database made by an older version
                connection.execute(f"ALTER TABLE attempts ADD COLUMN {column} {kind}")
    finally:
        connection.close()


@contextmanager
def transaction(connection: sqlite3.Connection) -> Iterator[None]:
    """All or nothing. Takes the write lock at once, so two devices cannot interleave."""
    connection.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        connection.execute("ROLLBACK")
        raise
    connection.execute("COMMIT")


@contextmanager
def snapshot(connection: sqlite3.Connection) -> Iterator[None]:
    """Every read inside sees the same moment, whatever other connections write meanwhile."""
    if connection.in_transaction:
        yield
        return
    connection.execute("BEGIN")
    try:
        yield
    finally:
        connection.execute("ROLLBACK")


def is_busy(error: sqlite3.OperationalError) -> bool:
    """True if another connection held the lock for too long. Trying again later will work."""
    return (error.sqlite_errorcode or 0) & 0xFF in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)


def clear_log(connection: sqlite3.Connection) -> bool:
    """Copy the write-ahead log into the database and empty it. False if a reader is in the way.
    Tablets cannot save while this waits, so it gives up sooner than an ordinary write does."""
    connection.execute(f"PRAGMA busy_timeout = {round(1000 * min(CLEAR_LOG_SECONDS, BUSY_SECONDS))}")
    return connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0] == 0


def found_in_files(connection: sqlite3.Connection, texts: Iterable[str]) -> bool:
    """Look for any of the texts in the raw bytes of the database and of its write-ahead log."""
    path = connection.execute("PRAGMA database_list").fetchone()["file"]
    files = [file.read_bytes() for file in (Path(path), Path(path + "-wal")) if file.exists()]
    return any(text.encode() in data for text in texts for data in files)


def utc_text(moment: datetime) -> str:
    """Fixed-width UTC text, so sorting the text sorts by time."""
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def attempts_by_learner(connection: sqlite3.Connection, class_id: str) -> dict[str, list[Attempt]]:
    """Attempts of every learner in the class who has consent; an empty list if they have none."""
    with snapshot(connection):
        history = {code: [] for code, consented in learners(connection, class_id).items() if consented}
        for row in connection.execute("SELECT * FROM attempts WHERE class_id = ?", (class_id,)):
            history[row["learner_code"]].append(_attempt(row))
    return history


def grades(connection: sqlite3.Connection, class_id: str) -> dict[str, int]:
    """Learner code -> the class (3 to 5) they are in."""
    rows = connection.execute("SELECT learner_code, grade FROM learners WHERE class_id = ?", (class_id,))
    return {row["learner_code"]: row["grade"] for row in rows}


def not_yet_taught(connection: sqlite3.Connection, class_id: str) -> list[str]:
    rows = connection.execute("SELECT skill_id FROM not_yet_taught WHERE class_id = ? ORDER BY skill_id", (class_id,))
    return [row["skill_id"] for row in rows]


def set_not_yet_taught(connection: sqlite3.Connection, class_id: str, skill_ids: Iterable[str]) -> None:
    """Replace the whole list."""
    with transaction(connection):
        connection.execute("DELETE FROM not_yet_taught WHERE class_id = ?", (class_id,))
        connection.executemany("INSERT INTO not_yet_taught VALUES (?, ?)", [(class_id, s) for s in set(skill_ids)])


def attempts_of(connection: sqlite3.Connection, learner_code: str) -> list[Attempt]:
    rows = connection.execute("SELECT * FROM attempts WHERE learner_code = ?", (learner_code,))
    return [_attempt(row) for row in rows]


def _attempt(row: sqlite3.Row) -> Attempt:
    return Attempt(
        event_id=row["event_id"],
        item_id=row["item_id"],
        skill_id=row["skill_id"],
        is_correct=bool(row["is_correct"]),
        misconception_id=row["misconception_id"],
        occurred_at=row["occurred_at"],
        device_id=row["device_id"],
        sequence=row["sequence"] or 0,
    )


def learners(connection: sqlite3.Connection, class_id: str) -> dict[str, bool]:
    """Learner code -> whether guardian consent is recorded."""
    rows = connection.execute(
        "SELECT learner_code, consents.learner_code IS NOT NULL AS consented"
        " FROM learners LEFT JOIN consents USING (learner_code)"
        " WHERE class_id = ? ORDER BY learner_code",
        (class_id,),
    )
    return {row["learner_code"]: bool(row["consented"]) for row in rows}
