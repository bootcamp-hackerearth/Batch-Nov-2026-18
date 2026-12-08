from pathlib import Path
import sys

from flask import url_for
from flask.testing import FlaskClient
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config
from api import create_app
from api.routes.trainees import hook_calls


@pytest.fixture
def client() -> FlaskClient:
    return create_app('config.TestConfig').test_client()


def test_health_and_factory_configs(client: FlaskClient, monkeypatch: pytest.MonkeyPatch) -> None:
    assert client.get('/health').get_json() == {'status': 'ok'}
    dev_app = create_app('config.DevelopmentConfig')
    test_app = create_app('config.TestConfig')
    assert dev_app is not test_app and dev_app.config['DEBUG'] and test_app.config['TESTING']

    monkeypatch.setattr(config.ProductionConfig, 'DATABASE_URL', '')
    with pytest.raises(config.ConfigError, match='DATABASE_URL'):
        create_app('config.ProductionConfig')


def test_trainee_routes_405_and_path(client: FlaskClient) -> None:
    assert client.get('/api/v1/trainees?status=active').get_json() == {'data': [], 'status_filter': 'active'}
    assert client.get('/api/v1/trainees/7').get_json() == {'id': 7}
    assert client.post('/api/v1/trainees').status_code == 201
    assert client.put('/api/v1/trainees/7').status_code == 200
    assert client.delete('/api/v1/trainees/7').status_code == 204
    assert client.delete('/api/v1/trainees').status_code == 405
    assert client.get('/api/v1/trainees/files/2026/dec/report.pdf').get_json() == {'filepath': '2026/dec/report.pdf'}


def test_batches_hook_and_url_for(client: FlaskClient, monkeypatch: pytest.MonkeyPatch) -> None:
    hook_calls.clear()
    assert client.get('/api/v1/batches').get_json() == {'data': []}
    assert hook_calls == []
    client.get('/api/v1/trainees/7')
    assert hook_calls == ['GET /api/v1/trainees/7']

    with create_app('config.TestConfig').test_request_context():
        assert url_for('trainees.get_trainee', trainee_id=7) == '/api/v1/trainees/7'
    monkeypatch.setattr(config.TestConfig, 'API_PREFIX', '/api/v2')
    with create_app('config.TestConfig').test_request_context():
        assert url_for('trainees.get_trainee', trainee_id=7) == '/api/v2/trainees/7'
