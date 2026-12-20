"""Assignment 4: Full CRUD lifecycle, status-code matrix, CORS, and coverage tests (Day 24)."""

import pytest


# Status code coverage matrix:
#   200 -> test_full_trainee_lifecycle, test_filtering_and_pagination_and_batches_relationship
#   201 -> test_full_trainee_lifecycle, test_filtering_and_pagination_and_batches_relationship
#   204 -> test_full_trainee_lifecycle
#   400 -> test_error_status_codes_matrix (missing field / malformed JSON)
#   404 -> test_error_status_codes_matrix, test_full_trainee_lifecycle (after delete), test_unknown_route_returns_json_404
#   409 -> test_error_status_codes_matrix (duplicate email IntegrityError handler)
#   422 -> test_error_status_codes_matrix (ScoreRangeError out of 0..100 or bool)
#   500 -> test_unhandled_exception_returns_json_500


def test_full_trainee_lifecycle(client):
    create = client.post(
        '/api/v1/trainees',
        json={'name': 'Frank', 'email': 'frank@ex.com', 'score': 70, 'batch_id': 1},
    )
    assert create.status_code == 201
    created_data = create.get_json()['data']
    assert created_data['name'] == 'Frank' and created_data['score'] == 70
    tid = created_data['id']

    fetched = client.get(f'/api/v1/trainees/{tid}')
    assert fetched.status_code == 200 and fetched.get_json()['data']['email'] == 'frank@ex.com'

    patched = client.patch(f'/api/v1/trainees/{tid}', json={'score': 85})
    assert patched.status_code == 200 and patched.get_json()['data']['score'] == 85

    replaced = client.put(
        f'/api/v1/trainees/{tid}',
        json={'name': 'Franklin', 'email': 'franklin@ex.com', 'score': 90, 'batch_id': 1},
    )
    assert replaced.status_code == 200 and replaced.get_json()['data']['name'] == 'Franklin'

    deleted = client.delete(f'/api/v1/trainees/{tid}')
    assert deleted.status_code == 204

    confirm = client.get(f'/api/v1/trainees/{tid}')
    assert confirm.status_code == 404 and confirm.get_json()['status'] == 'error'


def test_filtering_and_pagination_and_batches_relationship(client):
    for name, email, score in [
        ('Alice', 'alice@ex.com', 92),
        ('Bob', 'bob@ex.com', 55),
        ('Cara', 'cara@ex.com', 78),
    ]:
        assert (
            client.post(
                '/api/v1/trainees',
                json={'name': name, 'email': email, 'score': score, 'batch_id': 1},
            ).status_code
            == 201
        )

    passing = client.get('/api/v1/trainees?status=passing&page=1&per_page=1')
    assert passing.status_code == 200
    body = passing.get_json()
    assert len(body['data']) == 1 and body['data'][0]['name'] == 'Alice'

    # Stretch: GET /api/v1/batches/<id>/trainees via relationship
    b_res = client.get('/api/v1/batches/1/trainees')
    assert b_res.status_code == 200 and len(b_res.get_json()['data']) == 3

    b_create = client.post('/api/v1/batches', json={'name': 'Batch-2026-19'})
    assert b_create.status_code == 201
    assert client.get('/api/v1/batches').status_code == 200


def test_error_status_codes_matrix(client):
    # 400 Bad Request (missing required field / non-JSON)
    assert client.post('/api/v1/trainees', json={'name': 'Bob'}).status_code == 400
    assert client.post('/api/v1/trainees', data='not json').status_code == 400

    # 404 Not Found (missing trainee & missing batch)
    assert client.get('/api/v1/trainees/9999').status_code == 404
    assert client.get('/api/v1/batches/9999/trainees').status_code == 404
    assert (
        client.post(
            '/api/v1/trainees',
            json={'name': 'NoBatch', 'email': 'nb@ex.com', 'score': 80, 'batch_id': 9999},
        ).status_code
        == 404
    )

    # 422 Unprocessable Entity (ScoreRangeError)
    assert (
        client.post(
            '/api/v1/trainees',
            json={'name': 'Eve', 'email': 'eve@ex.com', 'score': 150, 'batch_id': 1},
        ).status_code
        == 422
    )

    # 409 Conflict (IntegrityError on duplicate unique email)
    assert (
        client.post(
            '/api/v1/trainees',
            json={'name': 'One', 'email': 'dup@ex.com', 'score': 70, 'batch_id': 1},
        ).status_code
        == 201
    )
    dup = client.post(
        '/api/v1/trainees',
        json={'name': 'Two', 'email': 'dup@ex.com', 'score': 75, 'batch_id': 1},
    )
    assert dup.status_code == 409 and dup.get_json()['status'] == 'error'


def test_unknown_route_returns_json_404_and_unhandled_returns_json_500(app, client):
    r404 = client.get('/api/v1/nonexistent-route')
    assert r404.status_code == 404 and r404.get_json()['status'] == 'error'

    app.config['TESTING'] = False  # Allow @app.errorhandler(500) to handle runtime exception
    r500 = client.get('/api/v1/debug-crash')
    assert r500.status_code == 500
    assert r500.get_json() == {'status': 'error', 'data': None, 'message': 'internal server error'}


def test_cors_allows_configured_origin_and_blocks_unknown(client):
    ok = client.get('/api/v1/trainees', headers={'Origin': 'http://localhost:5001'})
    assert ok.headers.get('Access-Control-Allow-Origin') == 'http://localhost:5001'

    blocked = client.get('/api/v1/trainees', headers={'Origin': 'https://evil.example.com'})
    assert blocked.headers.get('Access-Control-Allow-Origin') is None


def test_update_and_delete_edge_cases_closing_coverage_gaps(client):
    # Closes missing-target and invalid-update branches flagged by pytest --cov Missing column
    assert client.patch('/api/v1/trainees/999', json={'score': 50}).status_code == 404
    assert client.delete('/api/v1/trainees/999').status_code == 404
    t = client.post(
        '/api/v1/trainees',
        json={'name': 'Gina', 'email': 'gina@ex.com', 'score': 65, 'batch_id': 1},
    ).get_json()['data']['id']
    assert client.put(f'/api/v1/trainees/{t}', json={'name': 'OnlyName'}).status_code == 400
    assert client.patch(f'/api/v1/trainees/{t}', json={'name': ''}).status_code == 400
    assert client.post('/api/v1/batches', json={}).status_code == 400


# Stretch: Prove double consecutive test setup/teardown leaves zero residue across runs
def test_fixture_isolation_has_no_residue_after_earlier_tests(client):
    assert client.get('/api/v1/trainees').get_json()['data'] == []


# Reflection:
# Testing against a real disposable database (TestConfig) verifies genuine SQL constraints
# (UNIQUE IntegrityError, ForeignKey, real select().where() filtering, and rollback) that
# Day 14's mocked unit tests cannot verify. Conversely, Day 14's mocks test external network
# timeouts/failures without needing live external APIs — both complement each other.
