"""Shared Flask-SQLAlchemy and Flask-Migrate extensions (Day 23)."""

from flask_migrate import Migrate  # type: ignore[import-untyped]
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()
