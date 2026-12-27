"""Shared pytest fixtures for the Day 24 API test suite.

Day 14 yield pattern
====================
Every test gets a brand-new Flask app and a brand-new SQLite database:

    setup     create_app("config.TestConfig") -> db.create_all()
    yield     the test runs (app / client fixtures are available)
    teardown  db.session.remove() -> db.drop_all()

A fixture with a yield is split by pytest into setup (code before yield) and
teardown (code after yield); the teardown runs even when the test fails.

Why this is a genuinely separate test database
==============================================
* create_app("config.TestConfig") loads TestConfig, which pins
  SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:" - it never falls back to the
  .env value sqlite:///library_practice.db. The development database in
  instance/library_practice.db is therefore never opened by the tests.
* In-memory SQLite exists only for the lifetime of this app's engine. Each
  test gets its own app fixture instance, so tests cannot see each other's
  rows even if one fails before cleanup.
* The assertions below make the isolation explicit: if TestConfig ever stops
  pinning an in-memory URI, the fixtures fail loudly instead of quietly
  running DELETE/INSERT tests against the developer's real database.
* Tables are created before each test and dropped after it (yield pattern),
  so every test starts from an empty schema as well as an empty table.
"""

import pytest

from api import create_app
from api.extensions import db

# The only URI the test suite is allowed to run against.
TEST_DATABASE_URI = "sqlite:///:memory:"


@pytest.fixture
def app():
    """Fresh Flask app + fresh in-memory schema, created and dropped per test."""
    flask_app = create_app("config.TestConfig")

    # Guard rails: fail before touching anything if the test config is wrong.
    assert flask_app.config["TESTING"] is True
    assert flask_app.config["SQLALCHEMY_DATABASE_URI"] == TEST_DATABASE_URI
    assert flask_app.config["SQLALCHEMY_DATABASE_URI"] != "sqlite:///library_practice.db"

    # --- setup (Day 14 yield pattern) -------------------------------------
    with flask_app.app_context():
        db.create_all()
        yield flask_app
        # --- teardown ------------------------------------------------------
        # Remove the scoped session first so no connection/objects linger,
        # then drop every table this app created. dispose() closes the
        # engine's pooled SQLite connection, so Python does not emit
        # ResourceWarning: unclosed database at garbage-collection time.
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture
def client(app):
    """Flask test client bound to the per-test app and its in-memory database."""
    return app.test_client()
