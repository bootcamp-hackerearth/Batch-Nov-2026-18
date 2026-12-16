"""Flask app factory for library_api (S2-T26)."""

from pathlib import Path
import sys

from flask import Flask
from flask_sqlalchemy import SQLAlchemy

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import Config

db = SQLAlchemy()


def create_app(database_url: str | None = None) -> Flask:
    """Create a Flask app configured for MySQL or SQLite with ORM models."""
    app = Flask(__name__)
    app.config.from_object(Config)
    if database_url is not None:
        app.config['SQLALCHEMY_DATABASE_URI'] = database_url

    db.init_app(app)

    from app import models  # noqa: F401
    from app.routes import library_bp

    app.register_blueprint(library_bp, url_prefix='/api')

    with app.app_context():
        db.create_all()

    return app
