import dataclasses
import faulthandler
import itertools
import json
import random
import shutil
import sqlite3
import threading
import time
from datetime import timedelta
from unittest import mock

from fastapi.testclient import TestClient

from padhai import db
from padhai.api import create_app
from padhai.db import connect
from tests.helpers import CONSENT, NOW, PACK, ApiTest, event_id

MIX = [
    ("m_add_carry_p1", "no_regroup"), ("m_add_carry_p2", "no_regroup"), ("m_place_value_p1", "no_regroup"),
    ("m_place_value_p3", "no_regroup"), ("m_count_100_p1", "right"), ("m_count_100_p2", "right"),
]


class Sync(ApiTest):
    def setUp(self):
        super().setUp()
        self.code = self.learner()

    def mix(self, code: str | None = None, start: int = 1) -> list[dict]:
        return [self.event(code or self.code, n, item, choice) for n, (item, choice) in enumerate(MIX, start)]

    def view(self, client=None) -> list:
        """Everything the server concludes about the class."""
        client = client or self.client
        paths = ["/v1/class/heatmap", "/v1/class/groups", "/v1/class/plan", f"/v1/learners/{self.code}/diagnosis",
                 f"/v1/learners/{self.code}/next-item"]
        return [client.get(p, headers=self.teacher).json() for p in paths]

    def test_sending_again_changes_nothing(self):
        events = self.mix()
        self.assertEqual(self.statuses(events), ["accepted"] * 6)
        before = self.view()
        self.assertEqual(self.statuses(events + events), ["duplicate"] * 12)
        self.assertEqual(self.view(), before)

    def test_every_order_batch_size_and_repeat_gives_the_same_state(self):
        """All 24 orders of 4 events, plus 20 random orders of 12 events sent twice, each in its own database."""
        other = self.learner()
        events = self.mix() + self.mix(other, start=20)
        empty = self.path.with_name("empty.db")
        shutil.copyfile(self.path, empty)
        rng = random.Random(1)
        plans = [list(order) for order in itertools.permutations(events[:4])]
        plans += [rng.sample(events * 2, len(events) * 2) for _ in range(20)]
        views = {4: [], 12: []}
        for number, order in enumerate(plans):
            path = self.path.with_name(f"copy{number}.db")
            shutil.copyfile(empty, path)
            client = TestClient(create_app(path, PACK, clock=lambda: NOW))
            size = rng.randint(1, 7)
            for start in range(0, len(order), size):
                reply = client.post("/v1/sync", headers=self.device, json={"events": order[start : start + size]})
                self.assertEqual(reply.status_code, 200)
            views[len({e["event_id"] for e in order})].append(self.view(client))
        for group in views.values():
            self.assertTrue(all(v == group[0] for v in group))
        self.assertEqual((len(views[4]), len(views[12])), (24, 20))

    def test_a_clock_changed_between_batches_cannot_change_the_result(self):
        """The same answers in many orders and batch sizes. For each batch the tablet's clock is right, 2 hours
        fast or 3 hours slow, so the corrected times differ from run to run. The result must not."""
        mix = [("m_add_carry_p1", "no_regroup"), ("m_add_carry_p2", "right"), ("m_add_carry_p3", "no_regroup"),
               ("m_place_value_p1", "right"), ("m_add_carry_p4", "right"), ("m_place_value_p3", "no_regroup")]
        events = [self.event(self.code, 10 * n, item, choice) for n, (item, choice) in enumerate(mix, 1)]
        empty = self.path.with_name("empty.db")
        shutil.copyfile(self.path, empty)
        rng, views, orders = random.Random(2), [], set()
        for number, order in enumerate(rng.sample(list(itertools.permutations(events)), 30)):
            path = self.path.with_name(f"clock{number}.db")
            shutil.copyfile(empty, path)
            client = TestClient(create_app(path, PACK, clock=lambda: NOW))
            left = [*order, *rng.sample(events, 3)]
            while left:
                size = rng.randint(1, 4)
                batch, left = left[:size], left[size:]
                sent_at = (NOW + timedelta(hours=rng.choice([0, 2, -3]))).isoformat()
                reply = client.post("/v1/sync", headers=self.device, json={"events": batch, "sent_at": sent_at})
                self.assertLessEqual({r["status"] for r in reply.json()["results"]}, {"accepted", "duplicate"})
            views.append(self.view(client))
            connection = connect(path)
            orders.add(tuple(connection.execute("SELECT group_concat(item_id) FROM"
                                                " (SELECT item_id FROM attempts ORDER BY occurred_at)").fetchone()))
            connection.close()
        self.assertGreater(len(orders), 10)  # sorting by the corrected time alone would have differed
        self.assertTrue(all(view == views[0] for view in views))

    def test_one_bad_event_does_not_block_the_rest(self):
        good = self.event(self.code, 1)
        bad = self.event(self.code, 2, item_id="m_add_carry_p1") | {"item_id": "nothing"}
        self.assertEqual(self.statuses([bad, good, 5]), ["unknown_item", "accepted", "malformed"])

    def test_malformed_events(self):
        good = self.event(self.code, 1)
        for name, change in {
            "not a uuid": {"event_id": "1"}, "missing id": {"event_id": None}, "number": {"item_id": 7},
            "client says it is correct": {"is_correct": True}, "a name": {"name": "x"},
            "no sequence": {"sequence": None}, "sequence zero": {"sequence": 0}, "true": {"sequence": True},
            "huge sequence": {"sequence": 2**53 + 1}, "text sequence": {"sequence": "1"},
            "no time zone": {"occurred_at": "2026-12-26T05:00:00"}, "not a time": {"occurred_at": "yesterday"},
            "overflow": {"occurred_at": "0001-01-01T00:00:00+14:00"},
        }.items():
            with self.subTest(name):
                self.assertEqual(self.statuses([good | change]), ["malformed"])
        self.assertEqual(self.statuses([None, [], "x", {}]), ["malformed"] * 4)
        for field in good:  # half a Unicode character, which JSON can carry but UTF-8 cannot
            body = json.dumps({"events": [good | {field: "\ud800"}]})
            headers = self.device | {"Content-Type": "application/json"}
            reply = self.client.post("/v1/sync", headers=headers, content=body)
            self.assertEqual(reply.json()["results"][0]["status"], "rejected", field)
        self.assertEqual(self.rows("SELECT * FROM attempts"), [])

    def test_wrong_values(self):
        good = self.event(self.code, 1)
        self.assertEqual(self.statuses([good | {"chosen_option": "e"}]), ["unknown_option"])
        self.assertEqual(self.statuses([good | {"occurred_at": "1970-01-01T00:00:00Z"}]), ["clock_not_set"])
        late = self.sync([good | {"occurred_at": "2027-01-05T00:00:00Z"}])[0]
        self.assertEqual((late["reason"], late["retry"]), ("clock_in_future", True))

    def test_a_saved_answer_stays_a_duplicate_after_its_question_is_removed(self):
        event = self.event(self.code, 1)
        self.sync([event])
        smaller = dataclasses.replace(PACK, items={k: v for k, v in PACK.items.items() if k != event["item_id"]})
        client = TestClient(create_app(self.path, smaller, clock=lambda: NOW))
        send = lambda e: client.post("/v1/sync", headers=self.device, json={"events": [e]}).json()  # noqa: E731
        self.assertEqual(send(event)["results"][0]["status"], "duplicate")
        self.assertEqual(send(self.event(self.code, 2))["results"][0]["reason"], "unknown_item")

    def test_a_tablet_clock_a_little_ahead_is_fine_and_hours_ahead_is_not(self):
        for minutes, expected in ((5, "accepted"), (60, "clock_in_future")):
            event = self.event(self.code, minutes, occurred_at=(NOW + timedelta(minutes=minutes)).isoformat())
            self.assertEqual(self.statuses([event]), [expected])

    def test_a_wrong_tablet_clock_is_corrected_from_the_time_of_sending(self):
        for number, wrong_by in enumerate((timedelta(hours=9), timedelta(days=400), -timedelta(days=20000)), 1):
            event = self.event(self.code, number, occurred_at=(NOW + wrong_by - timedelta(minutes=30)).isoformat())
            for seconds, expected in ((0, "accepted"), (20, "duplicate")):  # sent again a little later
                self.now = NOW + timedelta(seconds=seconds)
                body = {"events": [event], "sent_at": (self.now + wrong_by).isoformat()}
                reply = self.client.post("/v1/sync", headers=self.device, json=body).json()
                self.assertEqual(reply["results"][0]["status"], expected)
            self.now = NOW
        times = {t for (t,) in self.rows("SELECT occurred_at FROM attempts")}
        self.assertEqual(times, {"2026-12-26T05:30:00.000000Z"})
        no_zone = {"events": [], "sent_at": "2026-12-26T05:30:00"}
        self.assertEqual(self.client.post("/v1/sync", headers=self.device, json=no_zone).status_code, 422)

    def test_pilot_form_questions_are_not_practice(self):
        event = self.event(self.code, 1) | {"item_id": PACK.forms["pre"].items[0].id}
        self.assertEqual(self.statuses([event]), ["unknown_item"])

    def test_the_server_decides_what_is_correct(self):
        self.sync([self.event(self.code, 1, choice="no_regroup"), self.event(self.code, 2)])
        rows = self.rows("SELECT is_correct, misconception_id FROM attempts ORDER BY occurred_at")
        self.assertEqual(rows, [(0, "no_regroup"), (1, None)])

    def test_reusing_an_event_id_for_another_answer(self):
        self.sync([self.event(self.code, 1)])
        before = self.view()
        for changed in (
            self.event(self.code, 1, choice="no_regroup"),
            self.event(self.code, 1, item_id="m_add_carry_p2"),
            self.event(self.learner(), 1),
            self.event(self.code, 1, occurred_at="2026-12-25T00:00:00Z"),
            self.event(self.code, 1, sequence=2),
        ):
            self.assertEqual(self.statuses([changed]), ["event_id_conflict"])
        self.assertEqual(self.view()[3:], before[3:])

    def test_the_same_moment_written_differently_is_a_duplicate(self):
        event = self.event(self.code, 1, occurred_at="2026-12-26T05:30:00+05:30")
        self.sync([event])
        same = event | {"occurred_at": "2026-12-26T00:00:00Z", "event_id": event["event_id"].upper()}
        self.assertEqual(self.statuses([same]), ["duplicate"])

    def test_batch_limits(self):
        events = [self.event(self.code, n) for n in range(1, 202)]
        self.assertEqual(self.statuses(events[:200]), ["accepted"] * 200)
        reply = self.client.post("/v1/sync", headers=self.device, json={"events": events})
        self.assertEqual(reply.status_code, 413)
        self.assertEqual(len(self.rows("SELECT * FROM attempts")), 200)

    def test_body_limits(self):
        big = self.client.post("/v1/sync", headers=self.device, content=b"x" * 300_000)
        self.assertEqual(big.status_code, 413)
        chunked = self.client.post("/v1/sync", headers=self.device, content=iter([b"{}"]))
        self.assertEqual(chunked.status_code, 411)

    def test_a_device_cannot_write_for_another_class(self):
        _, other_device = self.new_class()
        self.assertEqual(self.statuses([self.event(self.code, 1)], other_device), ["unknown_learner"])
        self.assertEqual(self.rows("SELECT * FROM attempts"), [])

    def test_classes_do_not_share_event_ids(self):
        """Otherwise one class could block, or discover, another class's events."""
        self.sync([self.event(self.code, 1)])
        teacher, device = self.new_class()
        self.assertEqual(self.statuses([self.event(self.learner(teacher=teacher), 1)], device), ["accepted"])

    def test_a_crash_in_the_middle_saves_nothing(self):
        events = self.mix()
        connection = connect(self.path)
        connection.execute(
            "CREATE TRIGGER power_cut BEFORE INSERT ON attempts WHEN NEW.item_id = 'm_place_value_p1'"
            " BEGIN SELECT RAISE(ABORT, 'power cut'); END"
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.sync(events)
        self.assertEqual(self.rows("SELECT * FROM attempts"), [])
        connection.execute("DROP TRIGGER power_cut")
        connection.close()
        self.assertEqual(self.statuses(events), ["accepted"] * 6)

    def test_attempts_are_append_only(self):
        self.sync([self.event(self.code, 1)])
        for sql in ("UPDATE attempts SET is_correct = 0", "DELETE FROM attempts"):
            with self.subTest(sql), self.assertRaisesRegex(sqlite3.IntegrityError, "append-only"):
                self.rows(sql)

    def test_two_devices_at_the_same_time(self):
        events = [self.event(self.code, n) for n in range(1, 41)]
        results = []

        def send():
            for start in range(0, 40, 5):
                results.extend(self.statuses(events[start : start + 5]))

        threads = [threading.Thread(target=send) for _ in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual((results.count("accepted"), results.count("duplicate")), (40, 120))

    def test_teachers_read_while_tablets_write(self):
        """No error, and no view of a child whose rows are only half there."""
        replies, stop = [], threading.Event()

        def call(client, *request, **body):
            replies.append(client.request(*request, **body).status_code)

        def read():
            client = TestClient(self.client.app)
            while not stop.is_set():
                for path in ("heatmap", "plan", "quiet"):
                    call(client, "GET", f"/v1/class/{path}", headers=self.teacher)

        def write(start):
            client = TestClient(self.client.app)
            for number in range(start, start + 12):
                code = client.post("/v1/learners", headers=self.teacher, json={"grade": 4}).json()["learner_code"]
                call(client, "POST", f"/v1/learners/{code}/consent", headers=self.teacher, json=CONSENT)
                call(client, "POST", "/v1/sync", headers=self.device, json={"events": [self.event(code, number)]})
                if number % 3 == 0:
                    call(client, "DELETE", f"/v1/learners/{code}", headers=self.teacher)

        readers = [threading.Thread(target=read) for _ in range(3)]
        writers = [threading.Thread(target=write, args=(n,)) for n in (10, 30, 50)]
        for thread in readers + writers:
            thread.daemon = True  # a stuck thread must not keep the test run alive
            thread.start()
        deadline = time.monotonic() + 120  # it takes about 2 seconds, or 15 on a very busy computer
        for thread in writers + readers:
            if thread is readers[0]:
                stop.set()
            thread.join(max(0, deadline - time.monotonic()))
        stop.set()
        if any(thread.is_alive() for thread in readers + writers):
            faulthandler.dump_traceback(all_threads=True)
            self.fail("reading and writing at the same time did not finish in 120 seconds; see the stacks above")
        self.assertLessEqual(set(replies), {200, 202, 204})
        self.assertEqual(self.rows("SELECT COUNT(*) FROM attempts"), [(24,)])

    def test_a_lock_that_lasts_too_long_gives_503_and_when_to_retry(self):
        blocker = connect(self.path)
        self.addCleanup(blocker.close)
        blocker.execute("BEGIN IMMEDIATE")
        with mock.patch.object(db, "BUSY_SECONDS", 0.1):
            reply = self.client.post("/v1/sync", headers=self.device, json={"events": [self.event(self.code, 1)]})
            self.assertEqual((reply.status_code, reply.headers["Retry-After"]), (503, "2"))
            self.get("/v1/class/plan")  # reading still works
        blocker.execute("ROLLBACK")
        self.assertEqual(self.statuses([self.event(self.code, 1)]), ["accepted"])

    def test_a_database_from_version_0_1_is_upgraded(self):
        event = self.event(self.code, 1)
        self.sync([event])
        connection = connect(self.path)
        connection.execute("ALTER TABLE attempts DROP COLUMN tablet_time")
        connection.execute("ALTER TABLE attempts DROP COLUMN sequence")
        connection.close()
        create_app(self.path, PACK)
        self.assertEqual(self.statuses([event, self.event(self.code, 2)]), ["duplicate", "accepted"])

    def test_batch_reply_has_index_and_id(self):
        reply = self.sync([self.event(self.code, 1), {"event_id": "bad"}])
        self.assertEqual(reply[0], {"index": 0, "event_id": event_id(1), "status": "accepted"})
        self.assertEqual(reply[1]["event_id"], None)
