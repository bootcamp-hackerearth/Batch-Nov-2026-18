import pytest
from flask import url_for
from api import create_app


@pytest.fixture
def client():
    app = create_app('config.TestConfig')
    return app.test_client()


def test_health(client):
    resp = client.get('/health')
    assert resp.status_code == 200
    assert resp.get_json() == {'status': 'ok'}


def test_independent_apps():
    dev_app = create_app('config.DevelopmentConfig')
    test_app = create_app('config.TestConfig')
    assert dev_app is not test_app
    assert dev_app.config['DEBUG'] is True
    assert test_app.config['TESTING'] is True


def test_trainees_routes_and_405(client):
    assert client.get('/api/v1/trainees?status=active').get_json() == {
        'data': [],
        'status_filter': 'active',
    }
    assert client.get('/api/v1/trainees/7').get_json() == {'id': 7}
    assert client.post('/api/v1/trainees').status_code == 201
    assert client.put('/api/v1/trainees/7').status_code == 200
    assert client.delete('/api/v1/trainees/7').status_code == 204
    # Automatic 405 on unlisted method:
    assert client.delete('/api/v1/trainees').status_code == 405


def test_batches_route(client):
    resp = client.get('/api/v1/batches')
    assert resp.status_code == 200
    assert resp.get_json()['resource'] == 'batches'


def test_url_for():
    app = create_app('config.TestConfig')
    with app.test_request_context():
        assert url_for('trainees.get_trainee', trainee_id=7) == '/api/v1/trainees/7'