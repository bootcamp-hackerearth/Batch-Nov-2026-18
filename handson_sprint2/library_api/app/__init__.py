"""Flask app factory with Flask-Migrate support for library_api (S2-T26, S2-T29)."""

from pathlib import Path
import sys

from flask import Flask
from flask_migrate import Migrate  # type: ignore[import-untyped]
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import Config


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
migrate = Migrate()


def create_app(database_url: str | None = None) -> Flask:
    """Create a Flask app configured for MySQL or SQLite with ORM & Flask-Migrate."""
    app = Flask(__name__)
    app.config.from_object(Config)
    if database_url is not None:
        app.config['SQLALCHEMY_DATABASE_URI'] = database_url

    db.init_app(app)
    migrate.init_app(app, db)

    from app import models  # noqa: F401
    from app.routes import library_bp

    app.register_blueprint(library_bp, url_prefix='/api')

    if 'db' not in sys.argv[1:]:
        with app.app_context():
            db.create_all()

    return app
