import json
from pathlib import Path
import sys

from flask.testing import FlaskClient
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from api import create_app
import api.routes.trainees as trainees_mod


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> FlaskClient:
    seed = [trainees_mod.Trainee(1, 'Alice', 92), trainees_mod.Trainee(2, 'Bob', 55)]
    monkeypatch.setattr(trainees_mod, 'TRAINEES', seed)
    monkeypatch.setattr(trainees_mod, '_next_id', 3)
    trainees_mod.hook_calls.clear()
    return create_app('config.TestConfig').test_client()


def test_validation_rules_and_envelope(client: FlaskClient) -> None:
    assert client.get('/health').get_json() == {'status': 'ok'}
    bad_payloads = [
        (None, 'valid JSON'),
        ({}, 'required fields'),
        ({'name': '   ', 'score': 90}, 'non-empty string'),
        ({'name': 'A' * 51, 'score': 90}, 'at most 50'),
        ({'name': 'Cara', 'score': '92'}, "got '92'"),
        ({'name': 'Cara', 'score': 200}, '0-100, got 200'),
    ]
    for body, fragment in bad_payloads:
        resp = client.post('/api/v1/trainees', json=body) if body is not None else client.post('/api/v1/trainees')
        payload = resp.get_json()
        assert resp.status_code == 400
        assert payload['status'] == 'error' and payload['data'] is None and fragment in payload['message']


def test_full_crud_put_vs_patch_and_conflict(client: FlaskClient) -> None:
    created = client.post('/api/v1/trainees', json={'name': 'Cara', 'score': 88})
    assert created.status_code == 201 and created.get_json()['data']['id'] == 3
    assert client.post('/api/v1/trainees', json={'name': 'alice', 'score': 70}).status_code == 409

    assert client.put('/api/v1/trainees/1', json={'score': 85}).status_code == 400
    patched = client.patch('/api/v1/trainees/1', json={'score': 85})
    assert patched.status_code == 200 and patched.get_json()['data']['name'] == 'Alice'
    assert patched.get_json()['data']['score'] == 85

    replaced = client.put('/api/v1/trainees/1', json={'name': 'Alice P', 'score': 95})
    assert replaced.status_code == 200 and replaced.get_json()['data']['name'] == 'Alice P'

    assert client.delete('/api/v1/trainees/2').status_code == 204
    assert client.get('/api/v1/trainees/2').status_code == 404
    assert client.delete('/api/v1/trainees').status_code == 405
    with pytest.raises(TypeError):
        json.dumps(trainees_mod.TRAINEES[0])


def test_filter_sort_and_pagination(client: FlaskClient) -> None:
    client.post('/api/v1/trainees', json={'name': 'Cara', 'score': 80})
    resp = client.get('/api/v1/trainees?status=passing&sort_by=score&page=1&per_page=1')
    body = resp.get_json()
    assert resp.status_code == 200
    assert body['total'] == 2 and body['page'] == 1 and body['per_page'] == 1
    assert body['data'][0]['name'] == 'Alice'

    assert client.get('/api/v1/trainees?sort_by=unknown').status_code == 400
    assert client.get('/api/v1/batches').get_json() == {'data': []}
