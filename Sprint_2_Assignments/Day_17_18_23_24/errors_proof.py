"""Day 24 Assignment 2 proof: JSON error handlers, the TraineeError map, and
the converted routes.

Run from Day_17_18_23_24:
    python errors_proof.py

Uses config.TestConfig (in-memory, no dev DB touched) with
PROPAGATE_EXCEPTIONS=False so an unhandled view exception reaches the 500
handler instead of being re-raised into the test client (TESTING=True would
otherwise propagate it). The real run's output is pasted at the bottom of this
file.

Since Assignment 3 the trainee routes are backed by SQLAlchemy instead of the
old in-memory list, so this script creates the tables in the in-memory SQLite
database and seeds Alice (id 1) and Bob (id 2) - the same two rows the old
TRAINEES list started with. That makes the 15-request baseline below still
directly comparable.
"""

import json
from datetime import datetime

from api import create_app
from api.exceptions import (
    TraineeError,
    TraineeNotFoundError,
    TraineeUnprocessableError,
    TraineeValidationError,
)
from api.extensions import db
from api.models import Trainee

app = create_app("config.TestConfig", PROPAGATE_EXCEPTIONS=False)

with app.app_context():
    db.create_all()
    db.session.add_all(
        [
            Trainee(id=1, name="Alice", score=92, joined=datetime(2026, 1, 5, 9, 30)),
            Trainee(id=2, name="Bob", score=55, joined=datetime(2026, 1, 6, 10, 0)),
        ]
    )
    db.session.commit()
    db.session.remove()


# ---------------------------------------------------------------------------
# Test-only routes. They are attached to this app instance inside the proof
# script, not to the real application, so a deliberately broken endpoint never
# ships with the API.
# ---------------------------------------------------------------------------
@app.get("/api/v1/_proof/broken")
def proof_broken():
    """Deliberately broken route: raises before returning anything."""
    raise ZeroDivisionError("simulated bug inside the view: 1 / 0")


@app.get("/api/v1/_proof/unprocessable")
def proof_unprocessable():
    """Demonstrates the 422 handler (valid JSON, failed business rule)."""
    raise TraineeUnprocessableError(
        "trainee record is unprocessable: enrollment already finalised"
    )


@app.get("/api/v1/_proof/base-error")
def proof_base_error():
    """Bare TraineeError -> the base-class handler catches it (500)."""
    raise TraineeError("unclassified trainee error")


client = app.test_client()


def show(label: str, response):
    """Print and return one response: status, content type and raw JSON body."""
    body = response.get_data(as_text=True).strip()
    print(f"\n{label}")
    print(f"  HTTP {response.status_code} | Content-Type: {response.headers.get('Content-Type')}")
    print(f"  body: {body}")
    return response


print("=" * 75)
print("Task 1 - HTTP handlers: 404 (bad URL) and 500 (broken route)")
print("=" * 75)

r404 = show("GET /api/v1/nonexistent-route", client.get("/api/v1/nonexistent-route"))
assert r404.status_code == 404
assert r404.headers["Content-Type"].startswith("application/json")
assert r404.get_json() == {
    "status": "error",
    "data": None,
    "message": "The requested URL was not found.",
}

r500 = show("GET /api/v1/_proof/broken", client.get("/api/v1/_proof/broken"))
assert r500.status_code == 500
assert r500.headers["Content-Type"].startswith("application/json")
assert r500.get_json() == {
    "status": "error",
    "data": None,
    "message": "An internal server error occurred.",
}
# The real exception text must not leak to the client.
assert "ZeroDivisionError" not in r500.get_data(as_text=True)
assert "simulated bug" not in r500.get_data(as_text=True)

print("\n" + "=" * 75)
print("Task 2 - TraineeError hierarchy handlers (400 / 404 / 422 / base)")
print("=" * 75)

r400 = show(
    'POST /api/v1/trainees {"name": "Alice", "score": 200}  -> TraineeValidationError',
    client.post("/api/v1/trainees", json={"name": "Alice", "score": 200}),
)
assert r400.status_code == 400 and r400.get_json()["message"] == "score must be 0-100, got 200"

r_hier_404 = show(
    "GET /api/v1/trainees/999  -> TraineeNotFoundError",
    client.get("/api/v1/trainees/999"),
)
assert r_hier_404.status_code == 404 and r_hier_404.get_json()["message"] == "trainee 999 not found"

r422 = show(
    "GET /api/v1/_proof/unprocessable  -> TraineeUnprocessableError",
    client.get("/api/v1/_proof/unprocessable"),
)
assert r422.status_code == 422 and r422.get_json()["message"].startswith("trainee record is unprocessable")

r_base = show(
    "GET /api/v1/_proof/base-error  -> bare TraineeError (base handler)",
    client.get("/api/v1/_proof/base-error"),
)
assert r_base.status_code == 500 and r_base.get_json()["message"] == "unclassified trainee error"

# The status code lives on the exception classes, so the map is declarative.
print("\nExceptions status_code map:")
for cls in (TraineeValidationError, TraineeNotFoundError, TraineeUnprocessableError, TraineeError):
    print(f"  {cls.__name__:26} -> {cls.status_code}")


print("\n" + "=" * 75)
print("Task 3 - converted routes: before (manual failure()) == after (raise)")
print("=" * 75)

# Same 15 requests captured against the old manual-failure version, in the
# same order (some requests mutate TRAINEES: create Grace, replace Bob, patch
# Alice, delete Bob). Expected values are the pre-refactor responses.
CASES = [
    ("GET", "/api/v1/trainees/999", None),
    ("POST", "/api/v1/trainees", None),
    ("POST", "/api/v1/trainees", {}),
    ("POST", "/api/v1/trainees", {"name": "   ", "score": 50}),
    ("POST", "/api/v1/trainees", {"name": "Alice", "score": 200}),
    ("POST", "/api/v1/trainees", {"name": "Grace", "score": 88}),
    ("PUT", "/api/v1/trainees/999", {"name": "X", "score": 50}),
    ("PUT", "/api/v1/trainees/1", {"score": 85}),
    ("PUT", "/api/v1/trainees/2", {"name": "Bobby", "score": 70}),
    ("PATCH", "/api/v1/trainees/999", {"score": 85}),
    ("PATCH", "/api/v1/trainees/1", {"score": 101}),
    ("PATCH", "/api/v1/trainees/1", {"name": ""}),
    ("PATCH", "/api/v1/trainees/1", {"score": 85}),
    ("DELETE", "/api/v1/trainees/999", None),
    ("DELETE", "/api/v1/trainees/2", None),
]

ERR = {"status": "error", "data": None}
EXPECTED = [
    (404, {**ERR, "message": "trainee 999 not found"}),
    (400, {**ERR, "message": "request body is required"}),
    (400, {**ERR, "message": "name and score are required fields"}),
    (400, {**ERR, "message": "name must be a non-empty string"}),
    (400, {**ERR, "message": "score must be 0-100, got 200"}),
    (201, {"status": "success", "data": {"id": 3, "joined": "<created-at-runtime>", "name": "Grace", "score": 88}, "message": "trainee created"}),
    (404, {**ERR, "message": "trainee 999 not found"}),
    (400, {**ERR, "message": "name and score are required fields"}),
    (200, {"status": "success", "data": {"id": 2, "joined": "2026-01-06T10:00:00", "name": "Bobby", "score": 70}, "message": "trainee replaced"}),
    (404, {**ERR, "message": "trainee 999 not found"}),
    (400, {**ERR, "message": "score must be 0-100, got 101"}),
    (400, {**ERR, "message": "name must be a non-empty string"}),
    (200, {"status": "success", "data": {"id": 1, "joined": "2026-01-05T09:30:00", "name": "Alice", "score": 85}, "message": "trainee updated"}),
    (404, {**ERR, "message": "trainee 999 not found"}),
    (204, None),
]

mismatches = 0
for i, ((method, path, body), (exp_status, exp_json)) in enumerate(zip(CASES, EXPECTED), start=1):
    response = client.open(path, method=method, json=body)
    text = response.get_data(as_text=True)
    payload = json.loads(text) if text else None
    # The created trainee's timestamp is "now", so normalise just that field.
    if (
        isinstance(payload, dict)
        and isinstance(payload.get("data"), dict)
        and payload["data"].get("name") == "Grace"
        and payload["data"].get("id") == 3
    ):
        payload["data"]["joined"] = "<created-at-runtime>"
    same = response.status_code == exp_status and payload == exp_json
    mismatches += 0 if same else 1
    req_label = f"{method} {path}" + (f" {json.dumps(body)}" if body is not None else "")
    print(f"{i:2}. {'OK ' if same else 'DIFF'} {response.status_code} {req_label}")
    if payload is not None:
        print(f"       {json.dumps(payload, sort_keys=True)}")

print(f"\nIdentical to the pre-refactor baseline: {len(CASES) - mismatches}/{len(CASES)} responses match")
assert mismatches == 0, f"{mismatches} converted-route responses changed"
print("ALL ASSERTIONS PASSED")


# ---------------------------------------------------------------------------
# Proof - actual output of `python errors_proof.py` (TestConfig in-memory,
# tables created and Alice/Bob seeded inside the script). Flask also logs the
# ZeroDivisionError traceback server-side; the client body shown below is all
# the caller receives.
# ---------------------------------------------------------------------------
#
# ===========================================================================
# Task 1 - HTTP handlers: 404 (bad URL) and 500 (broken route)
# ===========================================================================
#
# GET /api/v1/nonexistent-route
#   HTTP 404 | Content-Type: application/json
#   body: {"data":null,"message":"The requested URL was not found.","status":"error"}
#
# GET /api/v1/_proof/broken
#   HTTP 500 | Content-Type: application/json
#   body: {"data":null,"message":"An internal server error occurred.","status":"error"}
#
# ===========================================================================
# Task 2 - TraineeError hierarchy handlers (400 / 404 / 422 / base)
# ===========================================================================
#
# POST /api/v1/trainees {"name": "Alice", "score": 200}  -> TraineeValidationError
#   HTTP 400 | Content-Type: application/json
#   body: {"data":null,"message":"score must be 0-100, got 200","status":"error"}
#
# GET /api/v1/trainees/999  -> TraineeNotFoundError
#   HTTP 404 | Content-Type: application/json
#   body: {"data":null,"message":"trainee 999 not found","status":"error"}
#
# GET /api/v1/_proof/unprocessable  -> TraineeUnprocessableError
#   HTTP 422 | Content-Type: application/json
#   body: {"data":null,"message":"trainee record is unprocessable: enrollment already finalised","status":"error"}
#
# GET /api/v1/_proof/base-error  -> bare TraineeError (base handler)
#   HTTP 500 | Content-Type: application/json
#   body: {"data":null,"message":"unclassified trainee error","status":"error"}
#
# Exceptions status_code map:
#   TraineeValidationError     -> 400
#   TraineeNotFoundError       -> 404
#   TraineeUnprocessableError  -> 422
#   TraineeError               -> 500
#
# ===========================================================================
# Task 3 - converted routes: before (manual failure()) == after (raise)
# ===========================================================================
# 15 requests, same order as the pre-refactor baseline captured from the old
# manual-failure code. Every status code and JSON body matched (Grace's
# "joined" timestamp is the only runtime value, normalised for comparison):
#
#  1. OK  404 GET /api/v1/trainees/999
#  2. OK  400 POST /api/v1/trainees (no body) -> "request body is required"
#  3. OK  400 POST /api/v1/trainees {} -> "name and score are required fields"
#  4. OK  400 POST {"name": "   ", "score": 50} -> "name must be a non-empty string"
#  5. OK  400 POST {"name": "Alice", "score": 200} -> "score must be 0-100, got 200"
#  6. OK  201 POST {"name": "Grace", "score": 88} -> id 3, "trainee created"
#  7. OK  404 PUT /api/v1/trainees/999 -> "trainee 999 not found"
#  8. OK  400 PUT /api/v1/trainees/1 {"score": 85} -> "name and score are required fields"
#  9. OK  200 PUT /api/v1/trainees/2 {"name": "Bobby", "score": 70} -> "trainee replaced"
# 10. OK  404 PATCH /api/v1/trainees/999 {"score": 85} -> "trainee 999 not found"
# 11. OK  400 PATCH /api/v1/trainees/1 {"score": 101} -> "score must be 0-100, got 101"
# 12. OK  400 PATCH /api/v1/trainees/1 {"name": ""} -> "name must be a non-empty string"
# 13. OK  200 PATCH /api/v1/trainees/1 {"score": 85} -> "trainee updated"
# 14. OK  404 DELETE /api/v1/trainees/999 -> "trainee 999 not found"
# 15. OK  204 DELETE /api/v1/trainees/2 -> empty body
#
# Identical to the pre-refactor baseline: 15/15 responses match
# ALL ASSERTIONS PASSED
#
# ===========================================================================
# Notes
# ===========================================================================
# * Which routes were converted: ALL six trainee routes that previously
#   returned failure(...) by hand now raise exceptions instead -
#   create_trainee (TraineeValidationError), get_trainee (TraineeNotFoundError),
#   replace_trainee (TraineeNotFoundError / TraineeValidationError),
#   update_trainee (TraineeNotFoundError / TraineeValidationError x3) and
#   delete_trainee (TraineeNotFoundError). The manual failure() helper was
#   removed; success() still builds the success envelope.
# * Behaviour is unchanged because the handlers emit exactly what failure()
#   emitted: {"status": "error", "data": None, "message": msg} with the same
#   HTTP code and the same message text. Route code no longer mentions status
#   codes or jsonify for errors.
# * PROPAGATE_EXCEPTIONS=False is needed only for the test client: with
#   TESTING=True (or DEBUG=True) Flask re-raises an unhandled view exception
#   instead of calling the 500 handler. In production (DEBUG=False) the 500
#   handler runs normally; during local debugging the debugger still shows.
# * 404 and 500 are plain HTTP handlers: they return Content-Type
#   application/json, never Flask's HTML error page.
# * 422 is exercised through a test-only route because the existing trainee
#   endpoints only had 400 and 404 failures. Keeping their old 400s is what
#   makes the behaviour identical; a future endpoint could use
#   TraineeUnprocessableError for well-formed JSON that breaks a business rule.
# * Any other TraineeError subclass without its own handler (or a bare
#   TraineeError) falls through to the base-class handler, which uses the
#   exception's status_code (500 by default) and its message.
# * Re-verified after Assignment 3 (trainee routes moved from the in-memory
#   TRAINEES list to SQLAlchemy): db.create_all() + the two seed rows above
#   reproduce the same 15/15 responses, so the error contract did not change
#   when the storage layer did.
