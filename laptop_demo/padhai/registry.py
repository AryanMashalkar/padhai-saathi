"""Classes, access tokens, learners and guardian consent."""
import hashlib
import secrets
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta

from .db import clear_log, found_in_files, transaction, utc_text

CODE_ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"  # no 0/O or 1/I/L: children copy these by hand
TOKEN_LIFETIME = timedelta(days=365)


@dataclass(frozen=True)
class Caller:
    token_id: str
    class_id: str
    role: str


def _random_code(prefix: str, length: int) -> str:
    return prefix + "".join(secrets.choice(CODE_ALPHABET) for _ in range(length))


def _hash(token: str) -> str:
    # Tokens are 256 random bits, so a plain SHA-256 cannot be guessed. Passwords would need more.
    return hashlib.sha256(token.encode()).hexdigest()


def create_class(connection: sqlite3.Connection, now: datetime) -> tuple[str, str]:
    """Return (class id, teacher token). The token is shown once and only its hash is kept."""
    class_id = _random_code("C-", 6)
    with transaction(connection):
        connection.execute("INSERT INTO classes VALUES (?, ?)", (class_id, utc_text(now)))
        _, token = _insert_token(connection, class_id, "teacher", now)
    return class_id, token


def add_device(connection: sqlite3.Connection, class_id: str, now: datetime) -> tuple[str, str]:
    """Return (device id, device token)."""
    return _insert_token(connection, class_id, "device", now)


def _insert_token(connection, class_id: str, role: str, now: datetime) -> tuple[str, str]:
    token_id, token = _random_code("T-", 8), secrets.token_urlsafe(32)
    connection.execute(
        "INSERT INTO tokens VALUES (?, ?, ?, ?, ?)",
        (token_id, _hash(token), class_id, role, utc_text(now + TOKEN_LIFETIME)),
    )
    return token_id, token


def list_devices(connection: sqlite3.Connection, class_id: str) -> list[dict]:
    """The class's tablets. The last sync time helps to tell which one is lost."""
    rows = connection.execute(
        "SELECT token_id AS device_id, expires_at, MAX(received_at) AS last_new_answers_at"
        " FROM tokens LEFT JOIN attempts ON device_id = token_id"
        " WHERE tokens.class_id = ? AND role = 'device' GROUP BY token_id ORDER BY token_id",
        (class_id,),
    )
    return [dict(row) for row in rows]


def reset_teacher_token(connection: sqlite3.Connection, class_id: str, now: datetime) -> str | None:
    """Cancel every teacher token of the class and return a new one. None if there is no such class."""
    with transaction(connection):
        if not connection.execute("SELECT 1 FROM classes WHERE class_id = ?", (class_id,)).fetchone():
            return None
        connection.execute("DELETE FROM tokens WHERE class_id = ? AND role = 'teacher'", (class_id,))
        return _insert_token(connection, class_id, "teacher", now)[1]


def revoke_device(connection: sqlite3.Connection, class_id: str | None, device_id: str) -> bool:
    """Only an admin may leave the class out."""
    cursor = connection.execute(
        "DELETE FROM tokens WHERE token_id = ? AND ? IN (class_id, '*') AND role = 'device'",
        (device_id, class_id or "*"),
    )
    return cursor.rowcount == 1


def find_caller(connection: sqlite3.Connection, token: str, now: datetime) -> Caller | None:
    row = connection.execute(
        "SELECT token_id, class_id, role FROM tokens WHERE token_hash = ? AND expires_at > ?",
        (_hash(token), utc_text(now)),
    ).fetchone()
    return Caller(**row) if row else None


def enrol(connection: sqlite3.Connection, class_id: str, grade: int, pilot_arm: str | None) -> str:
    """Add a learner and return a random code. The teacher keeps the name-to-code list on paper."""
    code = _random_code("L-", 6)
    connection.execute("INSERT INTO learners VALUES (?, ?, ?, ?)", (code, class_id, grade, pilot_arm))
    return code


def record_consent(
    connection: sqlite3.Connection,
    learner_code: str,
    guardian: str,
    method: str,
    notice_version: str,
    caller: Caller,
    now: datetime,
) -> None:
    """Record consent. The first record is kept if this is sent twice."""
    connection.execute(
        "INSERT OR IGNORE INTO consents VALUES (?, ?, ?, ?, ?, ?)",
        (learner_code, guardian, method, notice_version, caller.token_id, utc_text(now)),
    )


def erase_learner(
    connection: sqlite3.Connection, class_id: str | None, learner_code: str, erased_by: str, now: datetime
) -> str:
    """Delete the learner and, through foreign keys, every row about them. This is also how a
    guardian withdraws consent. Only an admin may leave the class out.

    Returns "unknown_learner", "erased", or "erased_cleanup_pending": the rows are gone, but another
    request is still reading, so old bytes stay in the log file until it finishes."""
    with transaction(connection):
        row = connection.execute(
            "DELETE FROM learners WHERE learner_code = ? AND ? IN (class_id, '*') RETURNING class_id",
            (learner_code, class_id or "*"),
        ).fetchone()
        if row is None:
            return "unknown_learner"
        connection.execute(
            "INSERT INTO erasures VALUES (?, ?, ?)", (row["class_id"], utc_text(now)[:10], erased_by)
        )
    return _clean_up(connection, [learner_code])


def delete_class(connection: sqlite3.Connection, class_id: str, now: datetime) -> tuple[str, int]:
    """Delete a class, its tokens and every child in it. Return the result, as for erase_learner, and how
    many children were erased."""
    with transaction(connection):
        codes = [row[0] for row in connection.execute("SELECT learner_code FROM learners WHERE class_id = ?", (class_id,))]
        if connection.execute("DELETE FROM classes WHERE class_id = ?", (class_id,)).rowcount == 0:
            return "unknown_class", 0
        connection.executemany(
            "INSERT INTO erasures VALUES (?, ?, 'admin')", [(class_id, utc_text(now)[:10]) for _ in codes]
        )
    return _clean_up(connection, codes), len(codes)


def _clean_up(connection: sqlite3.Connection, learner_codes: list[str]) -> str:
    clean = clear_log(connection) and not found_in_files(connection, learner_codes)
    return "erased" if clean else "erased_cleanup_pending"
