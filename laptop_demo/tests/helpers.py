"""Shared set-up for the tests."""
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import UUID

from fastapi.testclient import TestClient

from padhai.api import create_app
from padhai.content import load_pack
from padhai.db import connect
from padhai.learner import Attempt
from padhai.registry import create_class

PACK = load_pack()
NOW = datetime(2026, 12, 26, 6, 0, tzinfo=timezone.utc)
CONSENT = {"guardian": "mother", "method": "signed_paper_form", "notice_version": "v1"}


def event_id(number: int) -> str:
    return str(UUID(int=number, version=4))


def option_for(item_id: str, choice: str) -> str:
    """choice is 'right' or a misconception id."""
    item = PACK.items[item_id]
    if choice == "right":
        return item.answer
    return next(o.id for o in item.options if o.misconception == choice)


def history(*answers: tuple[str, str]) -> list[Attempt]:
    """Attempts one minute apart, from (item id, choice) pairs."""
    result = []
    for number, (item_id, choice) in enumerate(answers, start=1):
        item = PACK.items[item_id]
        option = item.option(option_for(item_id, choice))
        result.append(Attempt(
            event_id=event_id(number),
            item_id=item_id,
            skill_id=item.skill,
            is_correct=option.id == item.answer,
            misconception_id=option.misconception,
            occurred_at=f"2026-12-25T{6 + number // 60:02}:{number % 60:02}:00.000000Z",
        ))
    return result


class ApiTest(unittest.TestCase):
    """A fresh database and one class with a teacher and a device."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.db"
        self.now = NOW
        self.client = TestClient(create_app(self.path, PACK, clock=lambda: self.now))
        self.teacher, self.device = self.new_class()

    def new_class(self) -> tuple[dict, dict]:
        connection = connect(self.path)
        _, token = create_class(connection, self.now)
        connection.close()
        teacher = {"Authorization": f"Bearer {token}"}
        device = self.client.post("/v1/class/devices", headers=teacher).json()["token"]
        return teacher, {"Authorization": f"Bearer {device}"}

    def learner(self, consent: bool = True, teacher: dict | None = None, **fields) -> str:
        teacher = teacher or self.teacher
        reply = self.client.post("/v1/learners", headers=teacher, json={"grade": 4} | fields)
        code = reply.json()["learner_code"]
        if consent:
            self.give_consent(code, teacher)
        return code

    def give_consent(self, code: str, teacher: dict | None = None) -> None:
        reply = self.client.post(f"/v1/learners/{code}/consent", headers=teacher or self.teacher, json=CONSENT)
        self.assertEqual(reply.status_code, 204)

    def event(self, code: str, number: int, item_id: str = "m_add_carry_p1", choice: str = "right", **changes):
        base = {
            "event_id": event_id(number),
            "learner_code": code,
            "item_id": item_id,
            "chosen_option": option_for(item_id, choice),
            "sequence": number,
            "occurred_at": (NOW - timedelta(hours=5) + timedelta(minutes=number)).isoformat(),
        }
        return base | changes

    def sync(self, events: list, device: dict | None = None) -> list[dict]:
        reply = self.client.post("/v1/sync", headers=device or self.device, json={"events": events})
        self.assertEqual(reply.status_code, 200, reply.text)
        return reply.json()["results"]

    def statuses(self, events: list, device: dict | None = None) -> list[str]:
        return [r.get("reason", r["status"]) for r in self.sync(events, device)]

    def get(self, path: str, headers: dict | None = None):
        reply = self.client.get(path, headers=headers or self.teacher)
        self.assertEqual(reply.status_code, 200, reply.text)
        return reply.json()

    def rows(self, sql: str, *values) -> list[tuple]:
        connection = connect(self.path)
        try:
            return [tuple(row) for row in connection.execute(sql, values)]
        finally:
            connection.close()
