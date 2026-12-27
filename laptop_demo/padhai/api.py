"""HTTP API. Start with: python -m uvicorn --factory padhai.api:create_app"""
import os
import sqlite3
from collections.abc import Callable, Iterator
from dataclasses import asdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from . import db as store
from . import followup, pilot, registry, teacher
from .ask import Asker, Composer
from .content import Pack, load_pack
from .db import attempts_by_learner, attempts_of, connect, create_schema, is_busy, learners, snapshot, utc_text
from .diagnosis import diagnose
from .next_item import choose_next
from .registry import Caller
from .sync import MAX_BATCH, sync_events

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "padhai.db"
MAX_BODY_BYTES = 256 * 1024
FIRST_CLASS = 3  # earlier topics are the very gaps this tool looks for, so they always count as taught


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")  # a field called "name" is an error, not ignored


class NewLearner(Body):
    grade: Literal[3, 4, 5]
    pilot_arm: Literal["programme", "comparison"] | None = None


class Consent(Body):
    guardian: Literal["mother", "father", "legal_guardian"]
    method: Literal["signed_paper_form", "thumbprint_with_witness"]
    notice_version: str = Field(pattern=r"^v\d{1,3}$")


class Batch(Body):
    events: list  # each event is checked on its own in sync.py
    sent_at: AwareDatetime | None = None  # the tablet's clock now, to correct a wrong one


class Question(Body):
    question: str = Field(min_length=1, max_length=300)


class NotYetTaught(Body):
    skills: list[str] = Field(max_length=50)


class PilotAnswers(Body):
    learner_code: str
    phase: Literal["pre", "post"]
    answers: dict[str, Literal["a", "b", "c", "d"] | None]


def database_path() -> Path:
    return Path(os.environ.get("PADHAI_DB", DEFAULT_DB))


def create_app(
    db_path: Path | str | None = None,
    pack: Pack | None = None,
    clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    composer: Composer | None = None,
) -> FastAPI:
    path = Path(db_path or database_path())
    path.parent.mkdir(parents=True, exist_ok=True)
    create_schema(path)
    pack = pack or load_pack()
    asker = Asker(pack, composer)
    # The built-in /docs page loads scripts from the internet, so it cannot work offline.
    app = FastAPI(title="Padhai Saathi", docs_url=None, redoc_url=None)

    @app.middleware("http")
    async def limit_body(request: Request, call_next):
        length = request.headers.get("content-length", "")
        if "transfer-encoding" in request.headers:
            return JSONResponse({"detail": "content_length_required"}, 411)
        if length.isdecimal() and int(length) > MAX_BODY_BYTES:
            return JSONResponse({"detail": "body_too_large"}, 413)
        return await call_next(request)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_: Request, error: RequestValidationError):
        # FastAPI's default repeats the input. It could hold a child's words, so say only what is wrong.
        return JSONResponse({"detail": "invalid_request", "problems": sorted({e["type"] for e in error.errors()})}, 422)

    @app.exception_handler(sqlite3.OperationalError)
    async def database_busy(_: Request, error: sqlite3.OperationalError):
        if not is_busy(error):
            raise error
        return JSONResponse({"detail": "busy_try_again"}, 503, {"Retry-After": "2"})

    def database() -> Iterator[sqlite3.Connection]:
        connection = connect(path)
        try:
            yield connection
        finally:
            connection.close()

    Database = Annotated[sqlite3.Connection, Depends(database)]

    def caller(db: Database, authorization: Annotated[str, Header()] = "") -> Caller:
        scheme, _, token = authorization.partition(" ")
        found = registry.find_caller(db, token, clock()) if scheme.lower() == "bearer" else None
        if found is None:
            raise HTTPException(401, "invalid_token", {"WWW-Authenticate": "Bearer"})
        return found

    def one_moment(db: Database) -> Iterator[sqlite3.Connection]:
        with snapshot(db):
            yield db

    # For routes that only read: all their queries see the same state of the class.
    Snapshot = Annotated[sqlite3.Connection, Depends(one_moment)]
    AnyRole = Annotated[Caller, Depends(caller)]

    def only(role: str):
        def check(who: AnyRole) -> Caller:
            if who.role != role:
                raise HTTPException(403, f"{role}_only")
            return who

        return Depends(check)

    Teacher = Annotated[Caller, only("teacher")]
    Device = Annotated[Caller, only("device")]

    def require_learner(db: sqlite3.Connection, who: Caller, code: str, consented: bool = True) -> None:
        known = learners(db, who.class_id)
        if code not in known:  # the same reply for another class's learner
            raise HTTPException(404, "unknown_learner")
        if consented and not known[code]:
            raise HTTPException(409, "consent_missing")

    def taught(db: sqlite3.Connection, who: Caller) -> dict[str, frozenset[str]]:
        """Learner code -> the skills that child should know by now."""
        not_yet = store.not_yet_taught(db, who.class_id)
        by_grade = {grade: pack.taught(grade, not_yet) for grade in (3, 4, 5)}
        return {code: by_grade[grade] for code, grade in store.grades(db, who.class_id).items()}

    @app.get("/v1/health")
    def health() -> dict:
        return {"status": "ok", "pack_version": pack.info.version, "review_status": pack.info.review_status}

    @app.get("/v1/content")
    def content(who: AnyRole) -> dict:
        """Everything a device needs offline. Practice answers are included so it can give feedback
        without a connection; the server still marks every attempt itself. Pilot forms are left out."""
        return {
            "pack": pack.info,
            "skills": list(pack.skills.values()),
            "items": list(pack.items.values()),
            "lessons": list(pack.cards.values()),
        }

    @app.post("/v1/class/devices", status_code=201)
    def add_device(who: Teacher, db: Database) -> dict:
        device_id, token = registry.add_device(db, who.class_id, clock())
        return {"device_id": device_id, "token": token, "note": "Shown once. Only a hash is stored."}

    @app.get("/v1/class/devices")
    def devices(who: Teacher, db: Database) -> list[dict]:
        return registry.list_devices(db, who.class_id)

    @app.delete("/v1/class/devices/{device_id}", status_code=204)
    def revoke_device(device_id: str, who: Teacher, db: Database) -> None:
        if not registry.revoke_device(db, who.class_id, device_id):
            raise HTTPException(404, "unknown_device")

    @app.get("/v1/learners")
    def list_learners(who: AnyRole, db: Database) -> list[dict]:
        return [{"learner_code": c, "consent": ok} for c, ok in learners(db, who.class_id).items()]

    @app.post("/v1/learners", status_code=201)
    def enrol(body: NewLearner, who: Teacher, db: Database) -> dict:
        return {"learner_code": registry.enrol(db, who.class_id, body.grade, body.pilot_arm)}

    @app.post("/v1/learners/{code}/consent", status_code=204)
    def consent(code: str, body: Consent, who: Teacher, db: Database) -> None:
        require_learner(db, who, code, consented=False)
        registry.record_consent(db, code, body.guardian, body.method, body.notice_version, who, clock())

    @app.delete("/v1/learners/{code}", status_code=204)
    def erase(code: str, who: Teacher, db: Database):
        result = registry.erase_learner(db, who.class_id, code, "teacher", clock())
        if result == "unknown_learner":
            raise HTTPException(404, result)
        if result == "erased_cleanup_pending":  # say so: 204 would claim that no byte is left
            return JSONResponse({"status": result}, 202)

    @app.get("/v1/learners/{code}/diagnosis")
    def diagnosis(
        code: str, who: Teacher, db: Snapshot, subject: Literal["maths", "reading"] | None = None
    ) -> dict:
        require_learner(db, who, code)
        return asdict(diagnose(attempts_of(db, code), pack, subject, taught(db, who)[code]))

    @app.get("/v1/learners/{code}/next-item")
    def next_item(
        code: str, who: AnyRole, db: Snapshot, subject: Literal["maths", "reading"] = "maths"
    ) -> dict:
        require_learner(db, who, code)
        grade, not_yet = store.grades(db, who.class_id)[code], store.not_yet_taught(db, who.class_id)
        chosen = choose_next(attempts_of(db, code), pack, grade, subject, not_yet)
        return {"reason": chosen.reason, "item": chosen.item.for_child()}

    @app.post("/v1/sync")
    def sync(body: Batch, who: Device, db: Database) -> dict:
        if len(body.events) > MAX_BATCH:
            raise HTTPException(413, f"at_most_{MAX_BATCH}_events")
        now = clock()
        return {"results": sync_events(db, pack, who, body.events, now, body.sent_at), "server_time": utc_text(now)}

    @app.post("/v1/ask")
    def ask(body: Question, who: AnyRole) -> dict:
        return asker.answer(body.question)

    def not_yet_view(skill_ids: list[str]) -> dict:
        blocked = [s for s in pack.skills if pack.up_to[s] & set(skill_ids)]
        return {"skills": skill_ids, "not_asked": blocked}  # also what builds on the marked skills

    @app.get("/v1/class/not-yet-taught")
    def get_not_yet_taught(who: Teacher, db: Database) -> dict:
        return not_yet_view(store.not_yet_taught(db, who.class_id))

    @app.put("/v1/class/not-yet-taught")
    def put_not_yet_taught(body: NotYetTaught, who: Teacher, db: Database) -> dict:
        """Replace the list of topics this class has not been taught yet this year."""
        if any(s not in pack.skills for s in body.skills):
            raise HTTPException(422, "unknown_skill")
        if any(pack.skills[s].grade < FIRST_CLASS for s in body.skills):
            raise HTTPException(422, "taught_in_an_earlier_class")
        store.set_not_yet_taught(db, who.class_id, body.skills)
        return not_yet_view(store.not_yet_taught(db, who.class_id))

    @app.get("/v1/class/heatmap")
    def heatmap(who: Teacher, db: Snapshot) -> dict:
        return teacher.heatmap(attempts_by_learner(db, who.class_id), pack, taught(db, who))

    @app.get("/v1/class/groups")
    def groups(who: Teacher, db: Snapshot) -> list[dict]:
        found = teacher.groups(attempts_by_learner(db, who.class_id), pack, taught(db, who))
        return [teacher.group_view(g, pack) for g in found]

    @app.get("/v1/class/plan")
    def plan(who: Teacher, db: Snapshot) -> dict:
        return teacher.plan(attempts_by_learner(db, who.class_id), pack, clock(), taught(db, who))

    @app.get("/v1/items/{item_id}/hint")
    def hint(item_id: str, chosen_option: str, who: AnyRole) -> dict:
        """After a wrong answer: the idea behind the skill, not the answer."""
        item = pack.items.get(item_id)
        if item is None or chosen_option not in [o.id for o in item.options]:
            raise HTTPException(404, "unknown_item_or_option")
        return followup.hint(pack, item_id, chosen_option)

    @app.get("/v1/class/follow-up")
    def follow_up(
        who: Teacher, db: Snapshot, skill: str, since: date,
        learner: Annotated[list[str], Query(min_length=1, max_length=50)],
    ) -> list[dict]:
        """Did the teacher's session on this skill help these children?"""
        if skill not in pack.skills:
            raise HTTPException(422, "unknown_skill")
        for code in learner:
            require_learner(db, who, code, consented=False)
        history = attempts_by_learner(db, who.class_id)
        return followup.follow_up({c: history.get(c, []) for c in learner}, skill, since, learner)

    @app.get("/v1/class/usage")
    def usage(who: Teacher, db: Snapshot) -> list[dict]:
        return followup.usage(attempts_by_learner(db, who.class_id), clock())

    @app.get("/v1/class/quiet")
    def quiet(who: Teacher, db: Snapshot) -> dict:
        waiting = [code for code, ok in learners(db, who.class_id).items() if not ok]
        history = attempts_by_learner(db, who.class_id)
        return {"no_recent_answers": teacher.quiet_learners(history, clock()), "waiting_for_consent": waiting}

    @app.get("/v1/pilot/forms/{phase}")
    def pilot_form(phase: Literal["pre", "post"], who: AnyRole) -> dict:
        form = pack.forms[phase]
        return {"id": form.id, "phase": phase, "items": [item.for_child() for item in form.items]}

    @app.post("/v1/pilot/submissions")
    def pilot_submit(body: PilotAnswers, who: Teacher, db: Database) -> dict:
        require_learner(db, who, body.learner_code)
        try:
            return {"status": pilot.submit(db, pack, body.learner_code, body.phase, body.answers, clock())}
        except pilot.SubmissionError as error:
            raise HTTPException(409, str(error)) from None

    @app.get("/v1/pilot/report")
    def pilot_report(who: Teacher, db: Database) -> dict:
        return pilot.report(pilot.load_scores(db, who.class_id))

    return app
