
import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Batch, Trainee


@pytest.fixture
def app():
    app = create_app(TestConfig)

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def batch(app):
    new_batch = Batch(
        name="Test Batch",
        started_on="2026-12-18"
    )

    db.session.add(new_batch)
    db.session.commit()

    return new_batch
