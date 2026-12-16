"""Flask application factory wiring Flask-SQLAlchemy and Flask-Migrate (Day 23)."""

from pathlib import Path
import sys

from flask import Flask
from flask.typing import ResponseReturnValue

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import Config, DevelopmentConfig
from extensions import db, migrate


def create_app(config_class: type[Config] = DevelopmentConfig) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    from api.models.author import Author  # noqa: F401
    from api.models.book import Book, Review  # noqa: F401

    db.init_app(app)
    migrate.init_app(app, db)

    @app.route('/health', methods=['GET'])
    def health() -> ResponseReturnValue:
        return {'status': 'ok'}, 200

    return app
