"""Day 24 Assignment 4 - full pytest suite for the trainees API.

Run from Day_17_18_23_24:
    python -m pytest --cov=api --cov-report=term-missing

Every test uses the fixtures from tests/conftest.py: a fresh
create_app("config.TestConfig") against the separate in-memory test database,
with tables created before and dropped after each test (Day 14 yield pattern).

Assertions check BOTH the HTTP status code and the response body content at
every step. The JSON envelope under test is:
    success: {"status": "success", "data": ..., "message": ...}
    error  : {"status": "error",   "data": None,  "message": ...}


Status code coverage table
==========================
Code  Where the API returns it              Test(s) covering it
----  ------------------------------------  ----------------------------------------------
200   GET /                                 test_root_index_returns_200
200   GET /api/v1/batches                   test_list_batches_returns_200
200   GET /api/v1/trainees (list/filter)    test_list_trainees_empty_returns_200,
                                            test_list_trainees_passing_filter_and_pagination,
                                            test_list_trainees_clamps_page_and_per_page
200   GET /api/v1/trainees/<id>             test_trainee_full_lifecycle,
                                            test_get_trainee_returns_200_with_body
200   PUT /api/v1/trainees/<id>             test_trainee_full_lifecycle (update step uses
                                            PATCH), test_replace_trainee_returns_200
200   PATCH /api/v1/trainees/<id>           test_trainee_full_lifecycle,
                                            test_patch_trainee_updates_only_supplied_fields
201   POST /api/v1/trainees                 test_trainee_full_lifecycle,
                                            test_create_trainee_returns_201_with_body
204   DELETE /api/v1/trainees/<id>          test_trainee_full_lifecycle,
                                            test_delete_trainee_returns_204_empty_body
400   POST /api/v1/trainees (validation)    test_create_trainee_rejects_invalid_payload_with_400
400   PUT /api/v1/trainees/<id>             test_replace_trainee_rejects_incomplete_payload_with_400
400   PATCH /api/v1/trainees/<id>           test_patch_trainee_rejects_invalid_values_with_400
404   GET /api/v1/trainees/<id> (missing)   test_trainee_full_lifecycle,
                                            test_get_trainee_missing_returns_404
404   PUT /api/v1/trainees/<id> (missing)   test_replace_trainee_missing_returns_404
404   PATCH /api/v1/trainees/<id> (missing) test_patch_trainee_missing_returns_404
404   DELETE /api/v1/trainees/<id> (missing) test_delete_trainee_missing_returns_404
404   unknown URL (global HTTP handler)     test_unknown_url_returns_json_404
409   (not returned by any route currently) NO TEST - the API has no 409 / Conflict path
422   global TraineeUnprocessableError      test_unprocessable_error_handler_returns_422
      handler (no production route raises  via a test-only route on the app fixture
      it yet; handlers are API code)        (asserts JSON envelope + status)
500   global unhandled-exception handler    test_unhandled_exception_returns_json_500
                                            (added as the gap-closing test - see bottom)
"""

from datetime import datetime

import pytest

from api.exceptions import TraineeUnprocessableError

TRAINEES_URL = "/api/v1/trainees"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def make_trainee(client, name: str = "Alice", score: int = 92) -> dict:
    """Create one trainee through the API and return the created data dict."""
    response = client.post(TRAINEES_URL, json={"name": name, "score": score})
    assert response.status_code == 201, response.get_data(as_text=True)
    return response.get_json()["data"]


def assert_error(response, status_code: int, message: str) -> None:
    """Assert the full Day 18 error envelope: status code + JSON body."""
    assert response.status_code == status_code
    assert response.headers["Content-Type"].startswith("application/json")
    assert response.get_json() == {
        "status": "error",
        "data": None,
        "message": message,
    }


# ===========================================================================
# Task 2 - full lifecycle: create -> get -> update -> delete -> confirm 404
# ===========================================================================
def test_trainee_full_lifecycle(client):
    # 1. CREATE -> 201 Created
    created = client.post(
        TRAINEES_URL, json={"name": "  Ada Lovelace  ", "score": 88}
    )
    assert created.status_code == 201
    created_body = created.get_json()
    assert created_body["status"] == "success"
    assert created_body["message"] == "trainee created"
    data = created_body["data"]
    assert data["id"] == 1
    assert data["name"] == "Ada Lovelace"      # surrounding spaces stripped
    assert data["score"] == 88
    assert set(data) == {"id", "name", "score", "joined"}
    # joined is a real ISO 8601 datetime string, not "now" or a raw datetime.
    datetime.fromisoformat(data["joined"])

    # 2. GET -> 200 OK, exactly the row that was created
    fetched = client.get(f"{TRAINEES_URL}/1")
    assert fetched.status_code == 200
    assert fetched.get_json() == {
        "status": "success",
        "data": data,
        "message": "trainee found",
    }

    # 3. UPDATE (PATCH: partial) -> 200 OK, score changes, name/joined do not
    updated = client.patch(f"{TRAINEES_URL}/1", json={"score": 95})
    assert updated.status_code == 200
    updated_body = updated.get_json()
    assert updated_body["status"] == "success"
    assert updated_body["message"] == "trainee updated"
    updated_data = updated_body["data"]
    assert updated_data == {**data, "score": 95}
    assert updated_data["name"] == "Ada Lovelace"
    assert updated_data["joined"] == data["joined"]

    # 4. DELETE -> 204 No Content, empty body (no JSON envelope on 204)
    deleted = client.delete(f"{TRAINEES_URL}/1")
    assert deleted.status_code == 204
    assert deleted.get_data() == b""

    # 5. CONFIRM 404 -> the row is gone
    missing = client.get(f"{TRAINEES_URL}/1")
    assert missing.status_code == 404
    assert missing.get_json() == {
        "status": "error",
        "data": None,
        "message": "trainee 1 not found",
    }


# ===========================================================================
# 201 - create
# ===========================================================================
def test_create_trainee_returns_201_with_body(client):
    first = client.post(TRAINEES_URL, json={"name": "Grace", "score": 88})
    assert first.status_code == 201
    first_body = first.get_json()
    assert first_body["status"] == "success"
    assert first_body["message"] == "trainee created"
    assert first_body["data"]["id"] == 1
    assert first_body["data"]["name"] == "Grace"
    assert first_body["data"]["score"] == 88

    # A second create gets the next auto-increment id and a later timestamp
    # (or equal if the clock resolution is coarse - only format is asserted).
    second = client.post(TRAINEES_URL, json={"name": "Eva", "score": 77})
    assert second.status_code == 201
    assert second.get_json()["data"]["id"] == 2
    assert second.get_json()["data"]["name"] == "Eva"

    listing = client.get(TRAINEES_URL).get_json()
    assert listing["total"] == 2
    assert [t["name"] for t in listing["data"]] == ["Grace", "Eva"]


# ===========================================================================
# 400 - validation on POST
# ===========================================================================
@pytest.mark.parametrize(
    ("payload", "message"),
    [
        (None, "request body is required"),
        ({}, "name and score are required fields"),
        ({"name": "Alice"}, "name and score are required fields"),
        ({"score": 50}, "name and score are required fields"),
        ({"name": "   ", "score": 50}, "name must be a non-empty string"),
        ({"name": 123, "score": 50}, "name must be a non-empty string"),
        ({"name": "Alice", "score": 200}, "score must be 0-100, got 200"),
        ({"name": "Alice", "score": -1}, "score must be 0-100, got -1"),
        ({"name": "Alice", "score": "88"}, "score must be 0-100, got 88"),
        ({"name": "Alice", "score": True}, "score must be 0-100, got True"),
    ],
)
def test_create_trainee_rejects_invalid_payload_with_400(client, payload, message):
    if payload is None:
        response = client.post(TRAINEES_URL)          # no body / no JSON at all
    else:
        response = client.post(TRAINEES_URL, json=payload)

    assert_error(response, 400, message)

    # A rejected create must not insert anything.
    listing = client.get(TRAINEES_URL).get_json()
    assert listing["data"] == []
    assert listing["total"] == 0


# ===========================================================================
# 200 - list: empty, ascending order, passing filter, pagination
# ===========================================================================
def test_list_trainees_empty_returns_200(client):
    response = client.get(TRAINEES_URL)
    assert response.status_code == 200
    assert response.get_json() == {
        "status": "success",
        "data": [],
        "message": "0 of 0 trainees",
        "page": 1,
        "per_page": 10,
        "total": 0,
    }


def test_list_trainees_passing_filter_and_pagination(client):
    # Seed 5 rows: passing scores are Alice 92, Grace 88, Eva 77.
    for name, score in [
        ("Alice", 92),
        ("Bob", 55),
        ("Grace", 88),
        ("David", 45),
        ("Eva", 77),
    ]:
        make_trainee(client, name, score)

    # Unfiltered first page, ordered by id, limited to 2 rows.
    page1_all = client.get(f"{TRAINEES_URL}?page=1&per_page=2")
    assert page1_all.status_code == 200
    body = page1_all.get_json()
    assert body["status"] == "success"
    assert body["message"] == "2 of 5 trainees"
    assert body["page"] == 1
    assert body["per_page"] == 2
    assert body["total"] == 5
    assert [(t["id"], t["name"], t["score"]) for t in body["data"]] == [
        (1, "Alice", 92),
        (2, "Bob", 55),
    ]

    # status=passing -> SQL WHERE score >= 60, total counts the filtered set.
    passing1 = client.get(
        f"{TRAINEES_URL}?status=passing&page=1&per_page=2"
    )
    assert passing1.status_code == 200
    body = passing1.get_json()
    assert body["status"] == "success"
    assert body["message"] == "2 of 3 trainees"
    assert body["page"] == 1
    assert body["per_page"] == 2
    assert body["total"] == 3                     # filtered total, not 5
    assert [(t["id"], t["name"], t["score"]) for t in body["data"]] == [
        (1, "Alice", 92),
        (3, "Grace", 88),
    ]

    # page 2 of the filtered set -> only Eva (offset 2, limit 2)
    passing2 = client.get(
        f"{TRAINEES_URL}?status=passing&page=2&per_page=2"
    )
    assert passing2.status_code == 200
    body = passing2.get_json()
    assert body["message"] == "1 of 3 trainees"
    assert body["page"] == 2
    assert body["total"] == 3
    assert [(t["id"], t["name"], t["score"]) for t in body["data"]] == [
        (5, "Eva", 77),
    ]


def test_list_trainees_clamps_page_and_per_page(client):
    for name, score in [("Alice", 92), ("Bob", 55), ("Eva", 77)]:
        make_trainee(client, name, score)

    # page=0 and per_page=-5 are invalid; both are clamped to 1 (no SQL
    # LIMIT -5 / negative OFFSET). status=anything-else behaves like no filter.
    response = client.get(
        f"{TRAINEES_URL}?status=unknown&page=0&per_page=-5"
    )
    assert response.status_code == 200
    body = response.get_json()
    assert body["page"] == 1
    assert body["per_page"] == 1
    assert body["total"] == 3
    assert body["message"] == "1 of 3 trainees"
    assert [(t["id"], t["name"]) for t in body["data"]] == [(1, "Alice")]


# ===========================================================================
# 200 / 404 - get one
# ===========================================================================
def test_get_trainee_returns_200_with_body(client):
    created = make_trainee(client, "Grace", 88)
    response = client.get(f"{TRAINEES_URL}/{created['id']}")
    assert response.status_code == 200
    assert response.get_json() == {
        "status": "success",
        "data": created,
        "message": "trainee found",
    }


def test_get_trainee_missing_returns_404(client):
    response = client.get(f"{TRAINEES_URL}/999")
    assert_error(response, 404, "trainee 999 not found")


# ===========================================================================
# 200 / 400 / 404 - PUT replace (full replacement: both fields required)
# ===========================================================================
def test_replace_trainee_returns_200(client):
    created = make_trainee(client, "Alice", 92)

    response = client.put(
        f"{TRAINEES_URL}/{created['id']}",
        json={"name": "  Alicia  ", "score": 70},
    )
    assert response.status_code == 200
    assert response.get_json() == {
        "status": "success",
        "data": {**created, "name": "Alicia", "score": 70},
        "message": "trainee replaced",
    }

    # A follow-up GET proves the UPDATE was committed to the database.
    fetched = client.get(f"{TRAINEES_URL}/{created['id']}").get_json()
    assert fetched["data"]["name"] == "Alicia"
    assert fetched["data"]["score"] == 70


def test_replace_trainee_rejects_incomplete_payload_with_400(client):
    created = make_trainee(client, "Alice", 92)

    # PUT is full replacement: sending only score is a 400, unlike PATCH.
    response = client.put(f"{TRAINEES_URL}/{created['id']}", json={"score": 85})
    assert_error(response, 400, "name and score are required fields")

    # Rejected replace leaves the original row untouched.
    fetched = client.get(f"{TRAINEES_URL}/{created['id']}").get_json()
    assert fetched["data"] == created


def test_replace_trainee_missing_returns_404(client):
    response = client.put(
        f"{TRAINEES_URL}/999", json={"name": "Ghost", "score": 50}
    )
    assert_error(response, 404, "trainee 999 not found")


# ===========================================================================
# 200 / 400 / 404 - PATCH update (partial: only supplied fields)
# ===========================================================================
def test_patch_trainee_updates_only_supplied_fields(client):
    created = make_trainee(client, "Alice", 92)

    # score only -> name untouched
    score_only = client.patch(f"{TRAINEES_URL}/{created['id']}", json={"score": 85})
    assert score_only.status_code == 200
    body = score_only.get_json()
    assert body["status"] == "success"
    assert body["message"] == "trainee updated"
    assert body["data"] == {**created, "score": 85}

    # name only -> score stays at the previously patched 85, spaces stripped
    name_only = client.patch(
        f"{TRAINEES_URL}/{created['id']}", json={"name": "  Alicia  "}
    )
    assert name_only.status_code == 200
    body = name_only.get_json()
    assert body["message"] == "trainee updated"
    assert body["data"]["name"] == "Alicia"
    assert body["data"]["score"] == 85
    assert body["data"]["joined"] == created["joined"]


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        (["not", "an", "object"], "request body must be a JSON object"),
        ({"name": ""}, "name must be a non-empty string"),
        ({"name": "   "}, "name must be a non-empty string"),
        ({"name": 7}, "name must be a non-empty string"),
        ({"score": 101}, "score must be 0-100, got 101"),
        ({"score": -5}, "score must be 0-100, got -5"),
        ({"score": "85"}, "score must be 0-100, got 85"),
        ({"name": "Changed", "score": 150}, "score must be 0-100, got 150"),
    ],
)
def test_patch_trainee_rejects_invalid_values_with_400(client, payload, message):
    created = make_trainee(client, "Alice", 92)

    response = client.patch(f"{TRAINEES_URL}/{created['id']}", json=payload)
    assert_error(response, 400, message)

    # Atomicity: even when "name" was valid and only score was bad, nothing
    # was half-applied - the row still has its original values.
    fetched = client.get(f"{TRAINEES_URL}/{created['id']}").get_json()
    assert fetched["data"] == created


def test_patch_trainee_missing_returns_404(client):
    response = client.patch(f"{TRAINEES_URL}/999", json={"score": 85})
    assert_error(response, 404, "trainee 999 not found")


# ===========================================================================
# 204 / 404 - DELETE
# ===========================================================================
def test_delete_trainee_returns_204_empty_body(client):
    created = make_trainee(client, "Alice", 92)

    response = client.delete(f"{TRAINEES_URL}/{created['id']}")
    assert response.status_code == 204
    assert response.get_data() == b""               # 204 has no response body
    assert response.get_json(silent=True) is None

    # Row is gone from GET one and from the list.
    assert_error(
        client.get(f"{TRAINEES_URL}/{created['id']}"),
        404,
        f"trainee {created['id']} not found",
    )
    listing = client.get(TRAINEES_URL).get_json()
    assert listing["data"] == []
    assert listing["total"] == 0


def test_delete_trainee_missing_returns_404(client):
    response = client.delete(f"{TRAINEES_URL}/999")
    assert_error(response, 404, "trainee 999 not found")


# ===========================================================================
# Global handlers and other routes: 200 / 404 / 422
# ===========================================================================
def test_unknown_url_returns_json_404(client):
    response = client.get("/api/v1/nonexistent-route")
    assert_error(response, 404, "The requested URL was not found.")


def test_root_index_returns_200(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json() == {
        "app": "Day 17 API",
        "message": "Hello from my Flask app!",
        "day": 17,
        "debug": False,                 # TestConfig has DEBUG=False
    }


def test_list_batches_returns_200(client):
    response = client.get("/api/v1/batches")
    assert response.status_code == 200
    assert response.get_json() == {
        "route": "batches-list",
        "method": "GET",
        "path": "/api/v1/batches",
        "batches": [],
    }


def test_unprocessable_error_handler_returns_422(app, client):
    """422 coverage for the TraineeUnprocessableError handler.

    No production route raises TraineeUnprocessableError yet (the trainee
    endpoints only produce 400/404), so a test-only route is registered on
    this test's app instance - never on the real application - to exercise
    the handler branch that is part of api/errors.py.
    """
    @app.get("/api/v1/_test/unprocessable")
    def _test_unprocessable():
        raise TraineeUnprocessableError(
            "trainee record is unprocessable: enrollment already finalised"
        )

    response = client.get("/api/v1/_test/unprocessable")
    assert_error(
        response,
        422,
        "trainee record is unprocessable: enrollment already finalised",
    )


# ===========================================================================
# Task 4 - the ONE additional test that closes the most important gap
# ===========================================================================
def test_unhandled_exception_returns_json_500(app, client):
    """Close the biggest Missing-column gap: the global 500 handler.

    The initial coverage run showed api/errors.py line 36 (the body of
    handle_internal_server_error) as missing: no test ever made a view raise
    an unhandled exception, so the guarantee "every error is JSON and internal
    details never leak" was unverified for the most likely failure mode in
    production. This test adds a deliberately broken test-only route, turns
    off exception propagation (with TESTING=True Flask would otherwise re-raise
    instead of calling the 500 handler), and checks both the status code and
    the JSON envelope - including that the exception text is NOT echoed.
    """
    secret = "db-password=super-secret-should-never-leak"

    @app.get("/api/v1/_test/boom")
    def _test_boom():
        raise RuntimeError(secret)

    # Only for this test's app instance; the real API never sets this.
    app.config["PROPAGATE_EXCEPTIONS"] = False

    response = client.get("/api/v1/_test/boom")

    assert_error(response, 500, "An internal server error occurred.")
    body_text = response.get_data(as_text=True)
    assert "RuntimeError" not in body_text
    assert "super-secret" not in body_text
    assert "Traceback" not in body_text


# ---------------------------------------------------------------------------
# Task 4 proof - actual coverage report before and after the one extra test
# ---------------------------------------------------------------------------
# Command (run from Day_17_18_23_24; pytest 9.2.0, pytest-cov 7.1.0):
#     python -m pytest --cov=api --cov-report=term-missing
#
# ===== BEFORE the extra test: 36 tests =====================================
#
# Initial Missing column:
#   api/errors.py       36, 62     <- 36 = body of the global 500 handler
#   api/__init__.py     40         <- env fallback when config has no URI
#   api/exceptions.py   42         <- optional status_code= override argument
#   api/models/author.py 71, 78    <- to_dict / __repr__
#   api/models/book.py  91, 101    <- to_dict / __repr__
#   api/models/trainee.py 40       <- __repr__
#   (api/routes/trainees.py already 100%, all 106 statements covered)
#
#   =============================== tests coverage ================================
#   _______________ coverage: platform win32, python 3.15.2-final-0 _______________
#
#   Name                     Stmts   Miss  Cover   Missing
#   ------------------------------------------------------
#   api\__init__.py             24      1    96%   40
#   api\errors.py               24      2    92%   36, 62
#   api\exceptions.py           17      1    94%   42
#   api\extensions.py            2      0   100%
#   api\models\__init__.py       4      0   100%
#   api\models\author.py        11      2    82%   71, 78
#   api\models\book.py          15      2    87%   91, 101
#   api\models\trainee.py       13      1    92%   40
#   api\routes\__init__.py       0      0   100%
#   api\routes\batches.py        6      0   100%
#   api\routes\trainees.py     106      0   100%
#   ------------------------------------------------------
#   TOTAL                      222      9    96%
#   ============================= 36 passed in 0.66s ==============================
#
# ===== The single most important gap, and the ONE test that closes it ======
#
# Chosen gap: api/errors.py line 36 - the body of handle_internal_server_error
# (the global HTTP 500 handler).
#
# Why this is the most important gap:
#   * Every trainee route is already 100% line-covered, so the gap is not in
#     CRUD/validation logic - it is in the error safety net that catches EVERY
#     unexpected production failure (bug, DB outage, bad data).
#   * The API contract says all errors are JSON with a generic message and no
#     leaked internals. Without a test, a regression that returns Flask's HTML
#     500 page or echoes the exception text would pass the whole suite.
#   * In the initial suite no test ever raised an unhandled exception, so the
#     handler could have been deleted and all 36 tests would still have passed.
#
# The one added test:
#   test_unhandled_exception_returns_json_500 - registers a test-only route
#   that raises RuntimeError("db-password=super-secret-should-never-leak"),
#   sets PROPAGATE_EXCEPTIONS=False on this test's app (with TESTING=True
#   Flask re-raises instead of calling the 500 handler), and asserts:
#     status 500, Content-Type application/json,
#     {"status":"error","data":None,"message":"An internal server error occurred."},
#     and none of "RuntimeError", "super-secret", "Traceback" in the body.
#
# Why the other Missing lines were deliberately left alone (only ONE test):
#   * api/errors.py 62 - base TraineeError fallback: no production route raises
#     a bare TraineeError; 422/400/404 specific handlers are already covered.
#   * api/exceptions.py 42 - per-instance status_code= override: no route
#     passes that argument.
#   * api/__init__.py 40 - env fallback for SQLALCHEMY_DATABASE_URI: only runs
#     when a config class has no URI (TestConfig pins the in-memory URI on
#     purpose; config_proof.py covers the config classes).
#   * Author/Book to_dict/__repr__ and Trainee.__repr__: library model helpers
#     from earlier assignments, not used by the trainee API routes; repr is
#     debugging output only.
#
# ===== AFTER the extra test: 37 tests (final report) ========================
#
#   =============================== tests coverage ================================
#   _______________ coverage: platform win32, python 3.15.2-final-0 _______________
#
#   Name                     Stmts   Miss  Cover   Missing
#   ------------------------------------------------------
#   api\__init__.py             24      1    96%   40
#   api\errors.py               24      1    96%   62
#   api\exceptions.py           17      1    94%   42
#   api\extensions.py            2      0   100%
#   api\models\__init__.py       4      0   100%
#   api\models\author.py        11      2    82%   71, 78
#   api\models\book.py          15      2    87%   91, 101
#   api\models\trainee.py       13      1    92%   40
#   api\routes\__init__.py       0      0   100%
#   api\routes\batches.py        6      0   100%
#   api\routes\trainees.py     106      0   100%
#   ------------------------------------------------------
#   TOTAL                      222      8    96%
#   ============================= 37 passed in 0.66s ==============================
#
# Result: api/errors.py line 36 is no longer in Missing (92% -> 96% for that
# file; the 500 handler is now verified end to end). Exactly one test was
# added for the gap, per the assignment wording.
#
# Notes:
#   * conftest.py teardown also calls db.engine.dispose() after drop_all() so
#     the in-memory SQLite connection is closed explicitly; without it Python
#     3.15 emitted ResourceWarning: unclosed database for each test's engine.
#   * The 422 test uses a test-only route for the same reason as the 500 test:
#     the handler exists in api/errors.py, but no production route currently
#     raises TraineeUnprocessableError. 409 is not implemented anywhere in the
#     API (no Conflict exception or route branch), so there is no 409 test.
# ---------------------------------------------------------------------------
