import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "quiz"))

from server import MAX_BODY, Quiz, Refused, make_server  # noqa: E402

from padhai.content import load_pack  # noqa: E402

PACK = load_pack()


class Clock:
    now = 0.0

    def __call__(self):
        self.now += 1
        return self.now


def room(*names, count=5):
    quiz = Quiz(PACK, clock=Clock())
    quiz.create("maths", count)
    tokens = [quiz.join(quiz.code, n) for n in names]
    return quiz, tokens


def play(quiz, token, right):
    for n in range(len(quiz.items)):
        q = quiz.child_view(token)["question"]
        item = PACK.items[q["id"]]
        option = item.answer if n < right else next(o.id for o in item.options if o.id != item.answer)
        quiz.answer(token, q["id"], option)


class QuizRules(unittest.TestCase):
    def test_same_questions_different_order_and_no_answer_sent(self):
        quiz, tokens = room(*[str(n) for n in range(12)], count=10)
        quiz.start()
        orders = {tuple(quiz.players[t]["order"]) for t in tokens}
        self.assertGreater(len(orders), 1)
        self.assertTrue(all(sorted(o) == list(range(10)) for o in orders))
        question = quiz.child_view(tokens[0])["question"]
        self.assertEqual({"id", "prompt", "options"}, set(question))
        self.assertTrue(all(set(o) == {"id", "text"} for o in question["options"]))

    def test_ranking_places_and_topics(self):
        quiz, (a, b, c, d) = room("a", "b", "c", "d")
        quiz.start()
        for token, right in ((a, 3), (b, 5), (c, 3), (d, 0)):
            play(quiz, token, right)
        self.assertEqual("done", quiz.stage)
        self.assertEqual(["b", "a", "c", "d"], [r["name"] for r in quiz.ranking()])  # a was quicker than c
        self.assertEqual(1, quiz.child_view(b)["place"])
        self.assertIsNone(quiz.child_view(d)["place"])
        self.assertEqual(9, sum(t["wrong"] for t in quiz.topics()))

    def test_one_answer_per_question_and_bad_joins(self):
        quiz, (a, _) = room("a", "b")
        for code, name in (("0000", "x"), (quiz.code, "A"), (quiz.code, "  ")):
            with self.assertRaises(Refused):
                quiz.join(code, name)
        quiz.start()
        q = quiz.child_view(a)["question"]
        quiz.answer(a, q["id"], PACK.items[q["id"]].answer)
        with self.assertRaises(Refused):
            quiz.answer(a, q["id"], PACK.items[q["id"]].answer)
        self.assertEqual(10, quiz.child_view(a)["score"])
        with self.assertRaises(Refused):
            quiz.join(quiz.code, "late")


class QuizServer(unittest.TestCase):
    def setUp(self):
        self.server = make_server(Quiz(PACK), "127.0.0.1", 0)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def send(self, path, body=None, headers=None):
        data = body if isinstance(body, bytes) or body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.url + path, data=data, headers={"Content-Type": "application/json", **(headers or {})})
        try:
            with urllib.request.urlopen(request, timeout=5) as reply:
                return reply.status, reply.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()

    def test_teacher_controls_need_this_laptops_address(self):
        self.assertEqual(200, self.send("/api/create", {"subject": "maths", "count": 5})[0])
        for path in ("/api/teacher", "/teacher"):
            self.assertEqual(403, self.send(path, headers={"Host": "evil.example:80"})[0])
        self.assertEqual(403, self.send("/api/start", {}, {"Host": "192.168.1.5:8100"})[0])

    def test_bad_requests_are_refused(self):
        self.assertEqual(400, self.send("/api/join", b"[1]")[0])
        self.assertEqual(400, self.send("/api/join", b"nonsense")[0])
        self.assertEqual(400, self.send("/api/join", b"x" * (MAX_BODY + 1))[0])
        self.assertEqual(400, self.send("/api/join", {}, {"Content-Type": "text/plain"})[0])
        self.assertEqual(404, self.send("/../server.py")[0])


if __name__ == "__main__":
    unittest.main()
