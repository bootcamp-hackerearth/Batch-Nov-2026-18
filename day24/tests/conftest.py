"""Pytest fixtures creating a fresh TestConfig app & isolated database per test (Day 24)."""

from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from api import create_app
from api.models.batch import Batch
from extensions import db


@pytest.fixture
def app():
    flask_app = create_app('config.TestConfig')
    with flask_app.app_context():
        db.create_all()
        db.session.add(Batch(name='Batch-2026-18'))
        db.session.commit()
        yield flask_app
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture
def client(app):
    return app.test_client()
