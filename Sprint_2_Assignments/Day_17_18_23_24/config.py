import os

from dotenv import load_dotenv

load_dotenv()

# .env is intentionally not committed. Matching line from Day_17/.gitignore:
#     .env
#
# Verified with git check-ignore -v .env:
#     .gitignore:2:.env    .env


class Config:
    """Base settings shared by every environment."""

    # Safe dev default so a fresh checkout can boot; production must set a
    # real SECRET_KEY in the environment.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-secret-change-me")

    # Explicit browser-origin allow-list for the JSON API (read by Flask-CORS
    # in api/__init__.py). Never "*" - the browser's same-origin policy is a
    # security boundary, so each origin must be a client that genuinely needs
    # access. Only the static CORS demo page (cors_demo/, port 5500) is a
    # cross-origin browser client, and the API ignores the browser's cookies
    # anyway (no auth yet), which is why credentials stay disallowed.
    CORS_ORIGINS = ["http://127.0.0.1:5500"]


class DevelopmentConfig(Config):
    """Local development: debugger and auto-reloader on."""

    DEBUG = True


class TestConfig(Config):
    """Automated tests: fast, isolated, in-memory database."""

    TESTING = True
    DATABASE_URL = "sqlite:///:memory:"
    # Pinned in-memory URI for Flask-SQLAlchemy; takes precedence over .env.
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(Config):
    """Production: debug off and DATABASE_URL is required.

    os.environ[...] (not .get) means a missing value raises KeyError as soon
    as this class is loaded, instead of starting the app against the wrong
    database. Fail fast, no default.
    """

    DEBUG = False
    DATABASE_URL = os.environ["DATABASE_URL"]

