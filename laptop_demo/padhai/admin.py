"""Commands for whoever runs the laptop.

python -m padhai.admin check-content                 validate the content pack
python -m padhai.admin create-class                  make a class and print its teacher token once
python -m padhai.admin list-classes                  class ids, with the number of children in each
python -m padhai.admin reset-teacher-token C-XXXXXX  cancel a lost teacher token and print a new one
python -m padhai.admin devices C-XXXXXX              tablets of a class and when each last sent answers
python -m padhai.admin revoke-device T-XXXXXXXX      block a lost tablet
python -m padhai.admin erase L-XXXXXX                erase a child, in whichever class they are
python -m padhai.admin delete-class C-XXXXXX         delete a class, its tokens and every child in it, for good
python -m padhai.admin pilot-report                  pilot results across every class in the database
"""
import argparse
import json
import sqlite3
import sys
from datetime import datetime, timezone

from . import registry
from .api import database_path
from .content import PackError, load_pack
from .db import connect, create_schema
from .pilot import load_scores, report

NEEDS_ID = {"reset-teacher-token", "devices", "revoke-device", "erase", "delete-class"}
COMMANDS = ["check-content", "create-class", "list-classes", *sorted(NEEDS_ID), "pilot-report"]


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m padhai.admin", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("command", choices=COMMANDS)
    parser.add_argument("id", nargs="?", help="the class, tablet or child code, where one is needed")
    options = parser.parse_args(arguments)
    if (options.command in NEEDS_ID) != (options.id is not None):
        parser.error(f"{options.command} {'needs' if options.command in NEEDS_ID else 'does not take'} an id")

    if options.command == "check-content":
        try:
            pack = load_pack()
        except PackError as error:
            print(f"Content pack refused:\n{error}", file=sys.stderr)
            return 1
        print(f"OK: {len(pack.skills)} skills, {len(pack.items)} items. Status: {pack.info.review_status}")
        return 0

    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    create_schema(path)
    connection = connect(path)
    try:
        return _run(connection, options.command, options.id)
    finally:
        connection.close()


def _run(connection: sqlite3.Connection, command: str, target: str | None) -> int:
    now = datetime.now(timezone.utc)
    if command == "create-class":
        class_id, token = registry.create_class(connection, now)
        print(f"Class: {class_id}\nTeacher token (shown once, keep it safe): {token}")
    elif command == "list-classes":
        for row in connection.execute(
            "SELECT class_id, COUNT(learner_code) FROM classes LEFT JOIN learners USING (class_id) GROUP BY class_id"
        ):
            print(f"{row[0]}  {row[1]} children")
    elif command == "reset-teacher-token":
        token = registry.reset_teacher_token(connection, target, now)
        if token is None:
            return _unknown(target)
        print(f"The old teacher token no longer works.\nNew teacher token (shown once, keep it safe): {token}")
    elif command == "devices":
        print(json.dumps(registry.list_devices(connection, target), indent=2))
    elif command == "revoke-device":
        if not registry.revoke_device(connection, None, target):
            return _unknown(target)
        print("Blocked. That tablet can no longer read or send anything.")
    elif command == "erase":
        result = registry.erase_learner(connection, None, target, "admin", now)
        return _unknown(target) if result == "unknown_learner" else _erased(result)
    elif command == "delete-class":
        result, children = registry.delete_class(connection, target, now)
        if result == "unknown_class":
            return _unknown(target)
        print(f"Class {target} is deleted, with {children} children.")
        return _erased(result)
    else:
        print(json.dumps(report(load_scores(connection)), indent=2))
    return 0


def _erased(result: str) -> int:
    if result == "erased_cleanup_pending":
        print("All rows are erased, but old bytes may remain in the log file. Stop the server, then run"
              " list-classes once to clear it.", file=sys.stderr)
        return 1
    print("Erased, and checked: no erased code is in the database file. Delete it from your backups yourself.")
    return 0


def _unknown(target: str) -> int:
    print(f"Nothing found for {target}.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
