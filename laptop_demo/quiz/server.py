"""Class quiz over the classroom Wi-Fi or a phone hotspot. No internet, nothing saved to disk.

    python quiz/server.py        then open the teacher link that it prints, on this laptop

The teacher makes a room, children join with its code, every child gets the same questions in a
different order, and the laptop does the marking. Scores live in memory until the window is closed.
"""
import argparse
import json
import random
import secrets
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from padhai.content import load_pack  # noqa: E402

POINTS = 10
MAX_PLAYERS = 60
MAX_BODY = 2000


class Refused(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


class Quiz:
    """One room at a time. Every method is called with the lock held."""

    def __init__(self, pack, clock=time.monotonic, rng=None):
        self.pack, self.clock, self.rng = pack, clock, rng or random.SystemRandom()
        self.lock = threading.Lock()
        self.stage, self.code, self.items, self.players = "none", "", [], {}

    def create(self, subject="maths", count=10):
        pool = [i for i in self.pack.items.values() if self.pack.skills[i.skill].subject == subject]
        if not pool:
            raise Refused("विषय सापडला नाही.")
        count = max(3, min(int(count), 30, len(pool)))
        by_skill = {}
        for item in self.rng.sample(pool, len(pool)):
            by_skill.setdefault(item.skill, []).append(item)
        chosen = []
        while len(chosen) < count:  # spread the questions over the topics
            for group in by_skill.values():
                if group and len(chosen) < count:
                    chosen.append(group.pop())
        self.items, self.players, self.stage = chosen, {}, "lobby"
        self.code = f"{self.rng.randrange(1000, 10000)}"

    def join(self, code, name):
        name = " ".join(str(name).split())[:16]
        if self.stage == "none" or str(code).strip() != self.code:
            raise Refused("खोलीचा क्रमांक चुकला आहे.")
        if self.stage != "lobby":
            raise Refused("स्पर्धा सुरू झाली आहे.")
        if not name:
            raise Refused("तुझे टोपणनाव किंवा हजेरी क्रमांक लिही.")
        if any(p["name"].casefold() == name.casefold() for p in self.players.values()):
            raise Refused("हे नाव आधीच घेतले आहे. दुसरे लिही.")
        if len(self.players) >= MAX_PLAYERS:
            raise Refused("खोली भरली आहे.")
        order = self.rng.sample(range(len(self.items)), len(self.items))
        options = [self.rng.sample([o.id for o in i.options], len(i.options)) for i in self.items]
        token = secrets.token_urlsafe(12)
        self.players[token] = {"name": name, "order": order, "options": options, "answers": {}, "score": 0, "seconds": 0.0, "since": 0.0}
        return token

    def start(self):
        if self.stage != "lobby" or not self.players:
            raise Refused("आधी मुलांना खोलीत येऊ द्या.")
        self.stage = "running"
        for player in self.players.values():
            player["since"] = self.clock()

    def end(self):
        if self.stage != "running":
            raise Refused("स्पर्धा सुरू नाही.")
        self.stage = "done"

    def player(self, token):
        if token not in self.players:
            raise Refused("पुन्हा खोलीत ये.", 404)
        return self.players[token]

    def answer(self, token, item_id, option):
        p = self.player(token)
        done = len(p["answers"])
        if self.stage != "running" or done >= len(self.items):
            raise Refused("आता उत्तर घेता येत नाही.", 409)
        index = p["order"][done]
        item = self.items[index]
        if item.id != item_id or option not in p["options"][index]:  # a second tap on the last question
            raise Refused("हा प्रश्न संपला आहे.", 409)
        p["answers"][index] = option
        p["score"] += POINTS if option == item.answer else 0
        now = self.clock()
        p["seconds"] += now - p["since"]
        p["since"] = now
        if all(len(x["answers"]) == len(self.items) for x in self.players.values()):
            self.stage = "done"

    def ranking(self):
        """Highest score first; the faster child wins a tie."""
        rows = sorted(self.players.values(), key=lambda p: (-p["score"], p["seconds"], p["name"]))
        return [{"rank": n, "name": p["name"], "score": p["score"], "answered": len(p["answers"])} for n, p in enumerate(rows, 1)]

    def child_view(self, token):
        p = self.player(token)
        done, total = len(p["answers"]), len(self.items)
        view = {"stage": self.stage, "name": p["name"], "done": done, "total": total, "score": p["score"]}
        if self.stage == "running" and done < total:
            index = p["order"][done]
            item = self.items[index]
            by_id = {o.id: o.text for o in item.options}
            view["question"] = {"id": item.id, "prompt": item.prompt.mr,
                                "options": [{"id": i, "text": by_id[i]} for i in p["options"][index]]}
        if self.stage == "done":  # only the first three are told a place, so that nobody is told they came last
            place = next(r["rank"] for r in self.ranking() if r["name"] == p["name"])
            view["place"] = place if place <= 3 and p["score"] > 0 else None
        return view

    def topics(self):
        """What the class found hard, so that the teacher knows what to teach again."""
        tally = {}
        for p in self.players.values():
            for index, option in p["answers"].items():
                item = self.items[index]
                wrong, asked = tally.get(item.skill, (0, 0))
                tally[item.skill] = (wrong + (option != item.answer), asked + 1)
        rows = [{"topic": self.pack.skills[s].name.mr, "wrong": w, "asked": a} for s, (w, a) in tally.items() if w]
        return sorted(rows, key=lambda r: -r["wrong"] / r["asked"])

    def teacher_view(self, join_url):
        return {"stage": self.stage, "code": self.code, "total": len(self.items), "join": join_url,
                "players": self.ranking(), "topics": self.topics()}


def make_server(quiz, host, port, join_url="", teacher_hosts=("127.0.0.1", "::1")):
    pages = {"/": "child.html", "/teacher": "teacher.html"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, status, body, kind="application/json; charset=utf-8"):
            data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def teacher_only(self):
            # the address must be this laptop, and so must the name used, or another web page could drive the quiz
            name = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            if self.client_address[0] not in teacher_hosts or name not in ("127.0.0.1", "localhost", "[::1]"):
                raise Refused("शिक्षकांचे पान फक्त या लॅपटॉपवर उघडते.", 403)

        def do_GET(self):
            path, _, query = self.path.partition("?")
            try:
                if path in pages:
                    if path == "/teacher":
                        self.teacher_only()
                    return self.reply(200, (HERE / pages[path]).read_bytes(), "text/html; charset=utf-8")
                with quiz.lock:
                    if path == "/api/me":
                        out = quiz.child_view(self.headers.get("X-Player", ""))
                    elif path == "/api/teacher":
                        self.teacher_only()
                        out = quiz.teacher_view(join_url)
                    else:
                        raise Refused("सापडले नाही.", 404)
                return self.reply(200, out)
            except Refused as error:
                return self.reply(error.status, {"error": str(error)})

        def do_POST(self):
            try:
                length = int(self.headers.get("Content-Length") or 0)
                if not 0 <= length <= MAX_BODY or self.headers.get_content_type() != "application/json":
                    raise Refused("चुकीची विनंती.")
                body = json.loads(self.rfile.read(length) or b"{}")
                if not isinstance(body, dict):
                    raise Refused("चुकीची विनंती.")
                out = {"ok": True}
                with quiz.lock:
                    if self.path == "/api/join":
                        out = {"token": quiz.join(body.get("code", ""), body.get("name", ""))}
                    elif self.path == "/api/answer":
                        quiz.answer(self.headers.get("X-Player", ""), body.get("item"), body.get("option"))
                    elif self.path in ("/api/create", "/api/start", "/api/end"):
                        self.teacher_only()
                        if self.path == "/api/create":
                            quiz.create(body.get("subject", "maths"), body.get("count", 10))
                        else:
                            getattr(quiz, self.path.rsplit("/", 1)[1])()
                    else:
                        raise Refused("सापडले नाही.", 404)
                return self.reply(200, out)
            except Refused as error:
                return self.reply(error.status, {"error": str(error)})
            except (ValueError, TypeError):
                return self.reply(400, {"error": "चुकीची विनंती."})

    return ThreadingHTTPServer((host, port), Handler)


def lan_address():
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("10.255.255.255", 1))
        return probe.getsockname()[0]
    except OSError:
        return ""
    finally:
        probe.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8100)
    args = parser.parse_args()
    address = lan_address()
    join = f"http://{address}:{args.port}" if address else ""
    server = make_server(Quiz(load_pack()), "0.0.0.0", args.port, join)
    print(f"\nTeacher (this laptop):  http://127.0.0.1:{args.port}/teacher")
    print(f"Children (same Wi-Fi):  {join or 'run ipconfig to find this laptop address, then add :' + str(args.port)}")
    print("Close this window to stop. Nothing is saved.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
