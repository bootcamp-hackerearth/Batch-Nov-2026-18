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
    app = create_app('config.TestConfig')
    return app.test_client()


def test_health_endpoint(client: FlaskClient) -> None:
    resp = client.get('/health')
    assert resp.status_code == 200
    assert resp.get_json() == {'status': 'ok'}


def test_independent_factory_configs() -> None:
    dev_app = create_app('config.DevelopmentConfig')
    test_app = create_app('config.TestConfig')

    assert dev_app is not test_app
    assert dev_app.config['DEBUG'] is True
    assert test_app.config['TESTING'] is True
    assert test_app.config['DATABASE_URL'] == 'sqlite:///:memory:'


def test_production_config_fails_fast_when_missing_db(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config.ProductionConfig, 'DATABASE_URL', '')
    with pytest.raises(config.ConfigError, match='DATABASE_URL'):
        create_app('config.ProductionConfig')


def test_trainee_routes_and_405(client: FlaskClient) -> None:
    assert client.get('/api/v1/trainees?status=active').get_json() == {
        'data': [],
        'status_filter': 'active',
    }
    assert client.get('/api/v1/trainees/7').get_json() == {'id': 7}
    assert client.post('/api/v1/trainees').status_code == 201
    assert client.put('/api/v1/trainees/7').status_code == 200
    assert client.delete('/api/v1/trainees/7').status_code == 204

    # Automatic 405 Method Not Allowed on GET/POST-only collection route
    assert client.delete('/api/v1/trainees').status_code == 405


def test_path_converter_accepts_slashes(client: FlaskClient) -> None:
    resp = client.get('/api/v1/trainees/files/2026/dec/report.pdf')
    assert resp.status_code == 200
    assert resp.get_json() == {'filepath': '2026/dec/report.pdf'}


def test_batches_blueprint_and_scoped_hook(client: FlaskClient) -> None:
    hook_calls.clear()
    batches_resp = client.get('/api/v1/batches')
    assert batches_resp.status_code == 200
    assert batches_resp.get_json() == {'data': []}
    assert hook_calls == []  # trainees_bp before_request did NOT fire

    client.get('/api/v1/trainees/7')
    assert hook_calls == ['GET /api/v1/trainees/7']


def test_url_for_prefix_insulation(monkeypatch: pytest.MonkeyPatch) -> None:
    app_v1 = create_app('config.TestConfig')
    with app_v1.test_request_context():
        assert url_for('trainees.get_trainee', trainee_id=7) == '/api/v1/trainees/7'

    monkeypatch.setattr(config.TestConfig, 'API_PREFIX', '/api/v2')
    app_v2 = create_app('config.TestConfig')
    with app_v2.test_request_context():
        assert url_for('trainees.get_trainee', trainee_id=7) == '/api/v2/trainees/7'
