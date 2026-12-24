
def test_list_trainees(client):
    response = client.get("/api/v1/trainees")

    assert response.status_code == 200
    assert response.is_json


def test_create_trainee(client, batch):
    response = client.post(
        "/api/v1/trainees",
        json={
            "name": "Alice",
            "email": "alice@example.com",
            "score": 92,
            "batch_id": batch.id
        }
    )

    assert response.status_code == 201
    assert response.get_json()["data"]["name"] == "Alice"


def test_full_trainee_lifecycle(client, batch):
    # CREATE
    create = client.post(
        "/api/v1/trainees",
        json={
            "name": "John",
            "email": "john@example.com",
            "score": 75,
            "batch_id": batch.id
        }
    )

    assert create.status_code == 201
    trainee_id = create.get_json()["data"]["id"]

    # GET
    get = client.get(
        f"/api/v1/trainees/{trainee_id}"
    )

    assert get.status_code == 200
    assert get.get_json()["data"]["name"] == "John"

    # PATCH
    update = client.patch(
        f"/api/v1/trainees/{trainee_id}",
        json={"score": 85}
    )

    assert update.status_code == 200
    assert update.get_json()["data"]["score"] == 85

    # DELETE
    delete = client.delete(
        f"/api/v1/trainees/{trainee_id}"
    )

    assert delete.status_code == 204

    # CONFIRM DELETION
    confirm = client.get(
        f"/api/v1/trainees/{trainee_id}"
    )

    assert confirm.status_code == 404


def test_get_missing_trainee(client):
    response = client.get("/api/v1/trainees/999999")

    assert response.status_code == 404
    assert response.is_json


def test_create_bad_score_422(client, batch):
    response = client.post(
        "/api/v1/trainees",
        json={
            "name": "Invalid User",
            "email": "invalid@example.com",
            "score": 150,
            "batch_id": batch.id
        }
    )

    assert response.status_code == 422
    assert response.is_json


def test_create_invalid_data_400(client):
    response = client.post(
        "/api/v1/trainees",
        json={
            "name": "",
            "email": "invalid@example.com"
        }
    )

    assert response.status_code == 400
    assert response.is_json


def test_duplicate_email_409(client, batch):
    payload = {
        "name": "First User",
        "email": "duplicate@example.com",
        "score": 80,
        "batch_id": batch.id
    }

    first = client.post(
        "/api/v1/trainees",
        json=payload
    )

    assert first.status_code == 201

    payload["name"] = "Second User"

    second = client.post(
        "/api/v1/trainees",
        json=payload
    )

    assert second.status_code == 409
    assert second.is_json


# STATUS CODE COVERAGE TABLE
#
# 200 -> test_list_trainees, test_full_trainee_lifecycle
# 201 -> test_create_trainee, test_full_trainee_lifecycle
# 204 -> test_full_trainee_lifecycle
# 400 -> test_create_invalid_data_400
# 404 -> test_get_missing_trainee, test_full_trainee_lifecycle
# 409 -> test_duplicate_email_409
# 422 -> test_create_bad_score_422
#
#
# ASSIGNMENT 4 REFLECTION
#
# The Flask test client simulates HTTP requests without
# starting a real web server.
#
# Pytest fixtures create a fresh test application and
# separate database for each test.
#
# The real MySQL test database verifies actual database
# operations, relationships, constraints and persistence.
#
# Mocked tests can verify application logic without relying
# on a real database, but they cannot prove that actual
# SQL queries and database constraints work correctly.
