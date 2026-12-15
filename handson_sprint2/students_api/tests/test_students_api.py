"""Tests for S2-T02, S2-T05, S2-T08 Students API, error handlers, and CORS."""

from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app
from config import ProductionConfig, TestingConfig


@pytest.fixture
def client():
    return create_app(TestingConfig).test_client()


def test_hello_and_config_classes():
    dev_app = create_app()
    assert dev_app.config['DEBUG'] is True
    assert ProductionConfig.DEBUG is False
    res = dev_app.test_client().get('/hello')
    assert res.status_code == 200 and res.get_json() == {'message': 'Hello from Flask!'}


def test_students_crud_and_validation(client):
    assert len(client.get('/api/students').get_json()) == 2
    assert client.get('/api/students/1').status_code == 200
    assert client.get('/api/students/99').status_code == 404

    assert client.post('/api/students').status_code == 400
    assert client.post('/api/students', json={'name': '', 'email': 'cara@example.com', 'score': 80}).status_code == 422
    assert client.post('/api/students', json={'name': 'Cara', 'email': 'bad', 'score': 80}).status_code == 422
    assert client.post('/api/students', json={'name': 'Cara', 'email': 'cara@example.com', 'score': 120}).status_code == 422
    assert client.post('/api/students', json={'name': 'Dup', 'email': 'alice@example.com', 'score': 70}).status_code == 409

    created = client.post('/api/students', json={'name': 'Cara', 'email': 'cara@example.com', 'score': 91})
    assert created.status_code == 201 and created.get_json()['id'] == 3

    updated = client.put('/api/students/3', json={'name': 'Cara M', 'email': 'cara@example.com', 'score': 95})
    assert updated.status_code == 200 and updated.get_json()['score'] == 95

    assert client.delete('/api/students/3').status_code == 200
    assert client.get('/api/students/3').status_code == 404


def test_json_error_handlers_and_cors(client):
    assert client.get('/unknown-route').get_json() == {'error': 'Resource not found'}
    r405 = client.delete('/hello')
    assert r405.status_code == 405 and r405.get_json() == {'error': 'Method not allowed'}

    cors_ok = client.get('/api/students', headers={'Origin': 'http://localhost:5001'})
    assert cors_ok.headers.get('Access-Control-Allow-Origin') == 'http://localhost:5001'

    cors_blocked = client.get('/api/students', headers={'Origin': 'http://localhost:9999'})
    assert cors_blocked.headers.get('Access-Control-Allow-Origin') is None
