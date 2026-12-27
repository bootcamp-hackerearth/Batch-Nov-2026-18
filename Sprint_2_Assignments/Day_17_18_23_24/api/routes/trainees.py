
from flask import Blueprint, jsonify, request
from sqlalchemy import func, select

from api.exceptions import TraineeNotFoundError, TraineeValidationError
from api.extensions import db
from api.models import Trainee

trainees_bp = Blueprint("trainees", __name__)

# A score >= PASS_MARK counts as passing for ?status=passing.
PASS_MARK = 60


def success(data=None, message=None, code=200, **extra):
    body = {"status": "success", "data": data}
    if message:
        body["message"] = message
    body.update(extra)
    return jsonify(body), code


# Error responses are no longer built here. Routes raise a TraineeError
# subclass and api/errors.py turns it into
# {"status": "error", "data": None, "message": ...} with the matching status.


@trainees_bp.before_request
def log_trainee_request():
    """Runs only for requests handled by a trainees_bp endpoint."""
    print(f"[trainees_bp] {request.method} {request.path}", flush=True)


def validate_trainee_payload(data: dict | None) -> str | None:
    """Return the first validation error, or None when the payload is valid.

    Unchanged from Day 18. Rules, checked in order:
      1. a request body must be present (not None)
      2. name and score must both be present
      3. name must be a non-empty string
      4. score must be an int in 0..100
    """
    if data is None:
        return "request body is required"

    if not isinstance(data, dict) or "name" not in data or "score" not in data:
        return "name and score are required fields"

    name = data["name"]
    if not isinstance(name, str) or not name.strip():
        return "name must be a non-empty string"

    score = data["score"]
    if type(score) is not int or not 0 <= score <= 100:
        return f"score must be 0-100, got {score}"

    return None


# ===========================================================================
# LIST  GET /api/v1/trainees[?status=passing&page=&per_page=]
# ===========================================================================
@trainees_bp.route("", methods=["GET"])
def list_trainees():
    passing_only = request.args.get("status") == "passing"
    page = max(request.args.get("page", default=1, type=int), 1)
    per_page = max(request.args.get("per_page", default=10, type=int), 1)

    # Filter FIRST (SQL WHERE), then count the filtered set, then paginate it
    # with LIMIT/OFFSET - the same order the Day 18 list version had to do by
    # hand, now expressed as SQL and evaluated by the database.
    filters = [Trainee.score >= PASS_MARK] if passing_only else []

    # total = number of rows matching the filter, ignoring pagination.
    total = db.session.scalar(
        select(func.count(Trainee.id)).where(*filters)
    )

    offset = (page - 1) * per_page
    stmt = (
        select(Trainee)
        .where(*filters)                 # no-op where() when unfiltered
        .order_by(Trainee.id)            # deterministic page boundaries
        .limit(per_page)
        .offset(offset)
    )
    page_items = db.session.scalars(stmt).all()

    return success(
        data=[trainee.to_dict() for trainee in page_items],
        message=f"{len(page_items)} of {total} trainees",
        page=page,
        per_page=per_page,
        total=total,  # FILTERED count, not the whole table
    )


# ===========================================================================
# CREATE  POST /api/v1/trainees
# ===========================================================================
@trainees_bp.route("", methods=["POST"])
def create_trainee():
    data = request.get_json(silent=True)
    print(f"POST {request.path} request.get_json(silent=True)={data!r}", flush=True)

    error = validate_trainee_payload(data)
    if error is not None:
        print(f"POST {request.path} rejected: {error}", flush=True)
        raise TraineeValidationError(error)   # -> 400 via global handler

    trainee = Trainee(
        name=data["name"].strip(),
        score=data["score"],
        # joined defaults to datetime.now when the row is flushed
    )
    db.session.add(trainee)
    db.session.commit()          # INSERT + assigns the auto-generated id
    return success(data=trainee.to_dict(), message="trainee created", code=201)


# ===========================================================================
# GET ONE  GET /api/v1/trainees/<id>
# ===========================================================================
@trainees_bp.route("/<int:trainee_id>", methods=["GET"])
def get_trainee(trainee_id: int):
    print(f"GET  {request.path}")
    trainee = db.session.get(Trainee, trainee_id)   # None if no such PK
    if trainee is None:
        raise TraineeNotFoundError(f"trainee {trainee_id} not found")  # -> 404
    return success(data=trainee.to_dict(), message="trainee found")


# ===========================================================================
# REPLACE  PUT /api/v1/trainees/<id>   (full replacement - both fields required)
# ===========================================================================
@trainees_bp.route("/<int:trainee_id>", methods=["PUT"])
def replace_trainee(trainee_id: int):
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError(f"trainee {trainee_id} not found")  # -> 404

    body = request.get_json(silent=True)
    print(f"PUT  {request.path} body={body!r}", flush=True)

    # PUT is a full replacement: both fields are required.
    error = validate_trainee_payload(body)
    if error is not None:
        raise TraineeValidationError(error)   # -> 400 via global handler

    # The object is persistent (loaded through this session), so changing
    # attributes is enough - no add(). commit() flushes the UPDATE.
    trainee.name = body["name"].strip()
    trainee.score = body["score"]
    db.session.commit()
    return success(data=trainee.to_dict(), message="trainee replaced")


# ===========================================================================
# UPDATE  PATCH /api/v1/trainees/<id>  (partial - only supplied fields)
# ===========================================================================
@trainees_bp.route("/<int:trainee_id>", methods=["PATCH"])
def update_trainee(trainee_id: int):
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError(f"trainee {trainee_id} not found")  # -> 404

    body = request.get_json(silent=True) or {}
    print(f"PATCH {request.path} body={body!r}", flush=True)

    if not isinstance(body, dict):
        raise TraineeValidationError("request body must be a JSON object")  # -> 400

    # PATCH is partial: validate every supplied field BEFORE mutating the row,
    # so a payload with a good name and a bad score cannot half-apply. The
    # error messages and their order (name first, then score) are unchanged.
    new_name = trainee.name
    new_score = trainee.score

    if "name" in body:
        name = body["name"]
        if not isinstance(name, str) or not name.strip():
            raise TraineeValidationError("name must be a non-empty string")  # -> 400
        new_name = name.strip()

    if "score" in body:
        score = body["score"]
        if type(score) is not int or not 0 <= score <= 100:
            raise TraineeValidationError(f"score must be 0-100, got {score}")  # -> 400
        new_score = score

    trainee.name = new_name
    trainee.score = new_score
    db.session.commit()          # dirty attribute tracking -> UPDATE
    return success(data=trainee.to_dict(), message="trainee updated")


# ===========================================================================
# DELETE  DELETE /api/v1/trainees/<id>
# ===========================================================================
@trainees_bp.route("/<int:trainee_id>", methods=["DELETE"])
def delete_trainee(trainee_id: int):
    print(f"DELETE {request.path}", flush=True)
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError(f"trainee {trainee_id} not found")  # -> 404
    db.session.delete(trainee)
    db.session.commit()
    return success(message=f"trainee {trainee_id} deleted", code=204)


# ---------------------------------------------------------------------------
# Proof - actual restart test: real Flask server processes + curl.exe.
#
# Database: instance/library_practice.db (SQLALCHEMY_DATABASE_URI from .env).
#   python init_db.py
#     -> Seeded Alice (id 1, score 92) and Bob (id 2, score 55).
#        Tables: ['authors', 'books', 'trainees']
# Server command, identical for both runs; only the process is stopped and a
# brand-new Python process is started for run 2:
#   python -m flask --app run run --port 5055 --no-reload
#
# NOTE on the curl commands below: on Windows PowerShell 5.1, quotes inside a
# JSON string on the native command line are stripped before curl.exe sees
# them (the first attempt returned 400 "request body is required"). Each JSON
# body was therefore written to a UTF-8 file and passed as -d @body.json; the
# HTTP method, URL, headers and resulting responses are the real ones.
# ---------------------------------------------------------------------------
#
# ===== SERVER RUN 1 (process pid 35696) ====================================
#
# $ curl -s http://127.0.0.1:5055/api/v1/trainees
# {"data":[{"id":1,"joined":"2026-01-05T09:30:00","name":"Alice","score":92},{"id":2,"joined":"2026-01-06T10:00:00","name":"Bob","score":55}],"message":"2 of 2 trainees","page":1,"per_page":10,"status":"success","total":2}
#   [HTTP 200]
#
# $ curl -s -X POST http://127.0.0.1:5055/api/v1/trainees \
#        -H "Content-Type: application/json" -d @grace.json     # {"name":"Grace","score":88}
# {"data":{"id":3,"joined":"2026-12-24T20:47:54.931624","name":"Grace","score":88},"message":"trainee created","status":"success"}
#   [HTTP 201]
#
# $ curl -s -X PATCH http://127.0.0.1:5055/api/v1/trainees/3 \
#        -H "Content-Type: application/json" -d @patch_grace.json   # {"score":91}
# {"data":{"id":3,"joined":"2026-12-24T20:47:54.931624","name":"Grace","score":91},"message":"trainee updated","status":"success"}
#   [HTTP 200]
#
# $ curl -s -X POST http://127.0.0.1:5055/api/v1/trainees \
#        -H "Content-Type: application/json" -d @david.json     # {"name":"David","score":45}
# {"data":{"id":4,"joined":"2026-12-24T20:47:55.002632","name":"David","score":45},"message":"trainee created","status":"success"}
#   [HTTP 201]
#
# $ curl -s -X POST http://127.0.0.1:5055/api/v1/trainees \
#        -H "Content-Type: application/json" -d @eva.json       # {"name":"Eva","score":77}
# {"data":{"id":5,"joined":"2026-12-24T20:47:55.034599","name":"Eva","score":77},"message":"trainee created","status":"success"}
#   [HTTP 201]
#
# $ curl -s "http://127.0.0.1:5055/api/v1/trainees?status=passing&page=1&per_page=2"
# {"data":[{"id":1,"joined":"2026-01-05T09:30:00","name":"Alice","score":92},{"id":3,"joined":"2026-12-24T20:47:54.931624","name":"Grace","score":91}],"message":"2 of 3 trainees","page":1,"per_page":2,"status":"success","total":3}
#   [HTTP 200]
#
# --- server process pid 35696 stopped, then started again (new Python process)
#
# ===== SERVER RUN 2 (after restart, process pid 21716) =====================
#
# $ curl -s http://127.0.0.1:5055/api/v1/trainees/3
# {"data":{"id":3,"joined":"2026-12-24T20:47:54.931624","name":"Grace","score":91},"message":"trainee found","status":"success"}
#   [HTTP 200]  -> created + patched row survived the restart, score still 91
#
# $ curl -s http://127.0.0.1:5055/api/v1/trainees
# {"data":[{"id":1,"joined":"2026-01-05T09:30:00","name":"Alice","score":92},{"id":2,"joined":"2026-01-06T10:00:00","name":"Bob","score":55},{"id":3,"joined":"2026-12-24T20:47:54.931624","name":"Grace","score":91},{"id":4,"joined":"2026-12-24T20:47:55.002632","name":"David","score":45},{"id":5,"joined":"2026-12-24T20:47:55.034599","name":"Eva","score":77}],"message":"5 of 5 trainees","page":1,"per_page":10,"status":"success","total":5}
#   [HTTP 200]
#
# $ curl -s "http://127.0.0.1:5055/api/v1/trainees?status=passing&page=1&per_page=2"
# {"data":[{"id":1,"joined":"2026-01-05T09:30:00","name":"Alice","score":92},{"id":3,"joined":"2026-12-24T20:47:54.931624","name":"Grace","score":91}],"message":"2 of 3 trainees","page":1,"per_page":2,"status":"success","total":3}
#   [HTTP 200]
#
# $ curl -s "http://127.0.0.1:5055/api/v1/trainees?status=passing&page=2&per_page=2"
# {"data":[{"id":5,"joined":"2026-12-24T20:47:55.034599","name":"Eva","score":77}],"message":"1 of 3 trainees","page":2,"per_page":2,"status":"success","total":3}
#   [HTTP 200]
#
# Contrast with Day 18's in-memory list: TRAINEES was a module-level Python
# list rebuilt as [Alice, Bob] every time the module was imported, so a new
# server process forgot Grace, David and Eva - id 3 would have answered 404
# and the list would have been back to 2 rows. Here the same module import only
# builds routes; the rows live in instance/library_practice.db, so the
# brand-new process reads the same five rows, the same score 91, and the same
# filtered/paginated totals.
#
# To replay from a clean slate: delete instance/library_practice.db, run
# `python init_db.py`, then repeat the curl calls above. The datetimes in the
# response are simply the wall-clock time each POST ran (joined defaults to
# datetime.now); the Alice/Bob timestamps are fixed because init_db.py seeds
# them explicitly to mirror the old dataclass list.
#
# The 15-request Day 24 error-handler proof (errors_proof.py) still passes
# 15/15 against these DB-backed routes once its in-memory TestConfig database
# is seeded with the same Alice/Bob rows.
# ---------------------------------------------------------------------------
