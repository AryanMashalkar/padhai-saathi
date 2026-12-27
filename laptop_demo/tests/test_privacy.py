import contextlib
import io
import json
import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

from padhai import admin, db
from padhai.db import connect
from tests.helpers import CONSENT, ApiTest


class Tokens(ApiTest):
    def test_every_route_needs_a_token(self):
        """Read from the app itself, so a new route cannot be forgotten."""
        checked = 0
        for path, methods in self.client.app.openapi()["paths"].items():
            if path == "/v1/health":
                continue
            for method in methods:
                url = path.replace("{code}", "x").replace("{device_id}", "x").replace("{phase}", "pre")
                for headers in ({}, {"Authorization": "Bearer wrong"}, {"Authorization": "Basic x"}):
                    reply = self.client.request(method, url, headers=headers)
                    self.assertEqual(reply.status_code, 401, (method, path))
                checked += 1
        self.assertGreaterEqual(checked, 18)

    def test_a_device_cannot_use_teacher_routes(self):
        code = self.learner()
        for method, path in [
            ("GET", "/v1/class/heatmap"), ("GET", "/v1/class/groups"), ("GET", "/v1/class/plan"),
            ("GET", "/v1/class/quiet"), ("GET", f"/v1/learners/{code}/diagnosis"), ("GET", "/v1/pilot/report"),
            ("POST", "/v1/learners"), ("POST", f"/v1/learners/{code}/consent"), ("DELETE", f"/v1/learners/{code}"),
            ("POST", "/v1/class/devices"), ("DELETE", "/v1/class/devices/x"), ("POST", "/v1/pilot/submissions"),
            ("GET", "/v1/class/not-yet-taught"), ("PUT", "/v1/class/not-yet-taught"),
        ]:
            with self.subTest(path):
                reply = self.client.request(method, path, headers=self.device)
                self.assertEqual(reply.status_code, 403)

    def test_a_teacher_token_cannot_sync(self):
        reply = self.client.post("/v1/sync", headers=self.teacher, json={"events": []})
        self.assertEqual(reply.status_code, 403)

    def test_another_class_sees_nothing(self):
        code = self.learner()
        self.sync([self.event(code, 1)])
        teacher, _ = self.new_class()
        for method, path, body in [
            ("GET", f"/v1/learners/{code}/diagnosis", None), ("GET", f"/v1/learners/{code}/next-item", None),
            ("DELETE", f"/v1/learners/{code}", None), ("POST", f"/v1/learners/{code}/consent", CONSENT),
        ]:
            with self.subTest(path):
                reply = self.client.request(method, path, headers=teacher, json=body)
                self.assertEqual(reply.status_code, 404)
        self.assertEqual(self.get("/v1/learners", teacher), [])
        self.assertEqual(self.get("/v1/class/heatmap", teacher)["rows"], [])
        self.assertEqual(len(self.get("/v1/learners")), 1)

    def test_tokens_are_stored_hashed(self):
        data = self.path.read_bytes()
        for headers in (self.teacher, self.device):
            self.assertNotIn(headers["Authorization"].removeprefix("Bearer ").encode(), data)

    def test_a_lost_device_can_be_revoked(self):
        added = self.client.post("/v1/class/devices", headers=self.teacher).json()
        device = {"Authorization": f"Bearer {added['token']}"}
        self.get("/v1/content", device)
        other_teacher, _ = self.new_class()
        path = f"/v1/class/devices/{added['device_id']}"
        self.assertEqual(self.client.delete(path, headers=other_teacher).status_code, 404)
        self.assertEqual(self.client.delete(path, headers=self.teacher).status_code, 204)
        self.assertEqual(self.client.get("/v1/content", headers=device).status_code, 401)

    def test_devices_are_listed_without_their_tokens(self):
        added = self.client.post("/v1/class/devices", headers=self.teacher).json()
        self.sync([self.event(self.learner(), 1)], {"Authorization": f"Bearer {added['token']}"})
        listed = {d["device_id"]: d for d in self.get("/v1/class/devices")}
        self.assertEqual(len(listed), 2)
        self.assertEqual(set(listed[added["device_id"]]), {"device_id", "expires_at", "last_new_answers_at"})
        self.assertIsNotNone(listed[added["device_id"]]["last_new_answers_at"])
        other_teacher, _ = self.new_class()
        self.assertEqual(len(self.get("/v1/class/devices", other_teacher)), 1)

    def admin(self, *arguments: str) -> tuple[int, str]:
        output = io.StringIO()
        with mock.patch.dict(os.environ, {"PADHAI_DB": str(self.path)}), contextlib.redirect_stdout(output), \
                contextlib.redirect_stderr(output):
            code = admin.main(list(arguments))
        return code, output.getvalue()

    def test_admin_can_reset_a_teacher_token(self):
        [(class_id,)] = self.rows("SELECT class_id FROM classes")
        code, output = self.admin("reset-teacher-token", class_id)
        fresh = {"Authorization": f"Bearer {output.strip().rsplit(' ', 1)[1]}"}
        self.assertEqual(code, 0)
        self.assertEqual(self.client.get("/v1/learners", headers=self.teacher).status_code, 401)
        self.now = datetime.now(timezone.utc)
        self.get("/v1/learners", fresh)
        self.get("/v1/content", self.device)  # tablets keep working
        self.assertEqual(self.admin("reset-teacher-token", "C-NOBODY")[0], 1)
        self.assertIn(class_id, self.admin("list-classes")[1])

    def test_admin_can_list_and_revoke_devices_and_erase(self):
        [(class_id,)] = self.rows("SELECT class_id FROM classes")
        [device] = json.loads(self.admin("devices", class_id)[1])
        self.assertEqual(self.admin("revoke-device", device["device_id"])[0], 0)
        self.assertEqual(self.client.get("/v1/content", headers=self.device).status_code, 401)
        code = self.learner()
        self.assertEqual(self.admin("erase", code)[0], 0)
        self.assertEqual(self.get("/v1/learners"), [])
        self.assertEqual(self.admin("erase", code)[0], 1)
        for wrong in (["erase"], ["list-classes", "x"]):
            with self.assertRaises(SystemExit):
                self.admin(*wrong)

    def test_admin_can_delete_a_whole_class(self):
        [(class_id,)] = self.rows("SELECT class_id FROM classes")
        other_teacher, _ = self.new_class()
        kept = self.learner(teacher=other_teacher)
        codes = [self.learner(), self.learner(consent=False)]
        self.sync([self.event(codes[0], n) for n in range(1, 30)])
        self.client.put("/v1/class/not-yet-taught", headers=self.teacher, json={"skills": ["m_division"]})
        code, output = self.admin("delete-class", class_id)
        self.assertEqual(code, 0, output)
        self.assertIn("2 children", output)
        for headers in (self.teacher, self.device):
            self.assertEqual(self.client.get("/v1/content", headers=headers).status_code, 401)
        for table in ("classes", "tokens", "learners", "attempts", "not_yet_taught"):
            self.assertNotIn(class_id, str(self.rows(f"SELECT * FROM {table}")), table)
        for learner in codes:
            self.assertNotIn(learner.encode(), self.path.read_bytes())
        self.assertEqual([e[2] for e in self.rows("SELECT * FROM erasures")], ["admin", "admin"])
        self.assertEqual([c["learner_code"] for c in self.get("/v1/learners", other_teacher)], [kept])
        self.assertEqual(self.admin("delete-class", class_id)[0], 1)

    def test_tokens_expire(self):
        self.now += timedelta(days=366)
        self.assertEqual(self.client.get("/v1/learners", headers=self.teacher).status_code, 401)


class ConsentAndErasure(ApiTest):
    def test_nothing_is_accepted_before_consent(self):
        code = self.learner(consent=False)
        event = self.event(code, 1)
        result = self.sync([event])[0]
        self.assertEqual((result["reason"], result["retry"]), ("consent_missing", True))
        self.assertEqual(self.client.get(f"/v1/learners/{code}/next-item", headers=self.device).status_code, 409)
        answers = {i["id"]: None for i in self.get("/v1/pilot/forms/pre")["items"]}
        body = {"learner_code": code, "phase": "pre", "answers": answers}
        self.assertEqual(self.client.post("/v1/pilot/submissions", headers=self.teacher, json=body).status_code, 409)
        self.assertEqual(self.rows("SELECT * FROM attempts"), [])
        self.assertEqual(self.rows("SELECT * FROM pilot_submissions"), [])
        self.give_consent(code)
        self.assertEqual(self.statuses([event]), ["accepted"])

    def test_erasing_a_learner_leaves_no_trace(self):
        code, other = self.learner(), self.learner()
        answers = {i["id"]: "a" for i in self.get("/v1/pilot/forms/pre")["items"]}
        body = {"learner_code": code, "phase": "pre", "answers": answers}
        self.assertEqual(self.client.post("/v1/pilot/submissions", headers=self.teacher, json=body).status_code, 200)
        self.sync([self.event(code, n) for n in range(1, 30)] + [self.event(other, 50)])
        self.assertIn(code.encode(), self.path.read_bytes())

        self.assertEqual(self.client.delete(f"/v1/learners/{code}", headers=self.teacher).status_code, 204)
        tables = [t for (t,) in self.rows("SELECT name FROM sqlite_master WHERE type = 'table'")]
        for table in tables:
            self.assertNotIn(code, str(self.rows(f"SELECT * FROM {table}")), table)
        self.assertNotIn(code.encode(), self.path.read_bytes(), "still readable in the file")
        self.assertEqual(self.rows("SELECT learner_code FROM attempts"), [(other,)])
        # A tablet that still holds the old answers cannot bring the child back.
        self.assertEqual(self.statuses([self.event(code, 1)]), ["unknown_learner"])
        self.assertEqual(self.client.delete(f"/v1/learners/{code}", headers=self.teacher).status_code, 404)

    def test_the_erasure_log_does_not_say_who(self):
        code = self.learner()
        self.client.delete(f"/v1/learners/{code}", headers=self.teacher)
        [(class_id,)] = self.rows("SELECT class_id FROM classes")
        self.assertEqual(self.rows("SELECT * FROM erasures"), [(class_id, "2026-12-26", "teacher")])

    def test_erasure_also_cleans_the_write_ahead_log(self):
        """With another connection open, new rows stay in the -wal file until a checkpoint."""
        open_elsewhere = connect(self.path)
        self.addCleanup(open_elsewhere.close)
        open_elsewhere.execute("SELECT * FROM learners").fetchall()
        code, log = self.learner(), self.path.with_name(self.path.name + "-wal")
        self.sync([self.event(code, n) for n in range(1, 30)])
        self.assertIn(code.encode(), log.read_bytes())
        self.assertEqual(self.client.delete(f"/v1/learners/{code}", headers=self.teacher).status_code, 204)
        self.assertNotIn(code.encode(), log.read_bytes() + self.path.read_bytes())

    def test_erasure_says_so_when_a_reader_blocks_the_cleaning(self):
        code = self.learner()
        self.sync([self.event(code, 1)])
        reader = connect(self.path)
        self.addCleanup(reader.close)
        reader.execute("BEGIN")
        reader.execute("SELECT * FROM learners").fetchall()
        with mock.patch.object(db, "BUSY_SECONDS", 0.2):
            reply = self.client.delete(f"/v1/learners/{code}", headers=self.teacher)
        self.assertEqual((reply.status_code, reply.json()), (202, {"status": "erased_cleanup_pending"}))
        self.assertEqual(self.get("/v1/learners"), [])
        reader.execute("ROLLBACK")
        reader.close()
        self.get("/v1/learners")  # the last connection to close empties the log
        files = [f for f in self.path.parent.iterdir() if f.name.startswith(self.path.name)]
        self.assertNotIn(code.encode(), b"".join(f.read_bytes() for f in files))

    def test_there_is_nowhere_to_put_a_name(self):
        for extra in ({"name": "Asha"}, {"phone": "9999999999"}, {"aadhaar": "1"}):
            reply = self.client.post("/v1/learners", headers=self.teacher, json={"grade": 4} | extra)
            self.assertEqual(reply.status_code, 422)
        consent = CONSENT | {"guardian": "Asha's mother"}
        reply = self.client.post(f"/v1/learners/{self.learner(False)}/consent", headers=self.teacher, json=consent)
        self.assertEqual(reply.status_code, 422)
        self.assertNotIn("Asha", reply.text)
        connection = connect(self.path)
        columns = {row["name"] for (table,) in self.rows("SELECT name FROM sqlite_master WHERE type = 'table'")
                   for row in connection.execute(f"PRAGMA table_info({table})")}
        connection.close()
        self.assertFalse(columns & {"name", "first_name", "phone", "mobile", "aadhaar", "address", "question"})

    def test_only_classes_3_to_5(self):
        for grade in (2, 6, "4", None):
            reply = self.client.post("/v1/learners", headers=self.teacher, json={"grade": grade})
            self.assertEqual(reply.status_code, 422)


if __name__ == "__main__":
    unittest.main()
