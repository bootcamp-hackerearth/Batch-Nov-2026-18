"""Flask application factory for MFG-CP-06 Sprint 2."""

from pathlib import Path
import sys

from flask import Flask, jsonify
from flask.typing import ResponseReturnValue
from flask_cors import CORS  # type: ignore[import-untyped]
from flask_migrate import Migrate  # type: ignore[import-untyped]
from flask_sqlalchemy import SQLAlchemy
from werkzeug.exceptions import HTTPException

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config
from db import Base, get_engine, get_session_factory, init_db

db_ext = SQLAlchemy(model_class=Base)
migrate = Migrate()


def create_app(database_url: str | None = None) -> Flask:
    """Create a configured Flask app backed by SQLAlchemy (SQLite or MySQL)."""
    app = Flask(__name__)
    target_url = database_url or config.DATABASE_URL
    app.config['SQLALCHEMY_DATABASE_URI'] = target_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = config.SECRET_KEY

    import db_models  # noqa: F401  # Register ORM tables on Base.metadata

    db_ext.init_app(app)
    migrate.init_app(app, db_ext)
    CORS(app, resources={r'/api/*': {'origins': config.CORS_ORIGINS}})

    skip_create_all = 'db' in sys.argv[1:]
    engine = get_engine(target_url) if skip_create_all else init_db(target_url)
    app.extensions['session_factory'] = get_session_factory(engine)

    from api.routes.breakdowns import breakdowns_bp
    from api.routes.reports import reports_bp
    from api.routes.work_orders import work_orders_bp

    app.register_blueprint(breakdowns_bp, url_prefix='/api/v1/breakdowns')
    app.register_blueprint(work_orders_bp, url_prefix='/api/v1/work-orders')
    app.register_blueprint(reports_bp, url_prefix='/api/v1/reports')

    @app.errorhandler(HTTPException)
    def handle_http_error(err: HTTPException) -> ResponseReturnValue:
        return jsonify({'error': err.description}), err.code or 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(_err: Exception) -> ResponseReturnValue:
        return jsonify({'error': 'internal server error'}), 500

    @app.route('/', methods=['GET'])
    def index() -> ResponseReturnValue:
        return {
            'service': 'MFG-CP-06 Maintenance Work Order API',
            'status': 'ok',
            'endpoints': [
                'GET /health',
                'POST /api/v1/breakdowns',
                'GET /api/v1/work-orders',
                'POST /api/v1/work-orders/<wo_id>/assign',
                'POST /api/v1/work-orders/<wo_id>/start',
                'POST /api/v1/work-orders/<wo_id>/parts',
                'POST /api/v1/work-orders/<wo_id>/complete',
                'POST /api/v1/work-orders/<wo_id>/close',
                'GET /api/v1/reports/mttr',
                'GET /api/v1/reports/repeats',
            ],
        }, 200

    @app.route('/health', methods=['GET'])
    def health() -> ResponseReturnValue:
        return {'status': 'ok'}, 200

    @app.cli.command('seed')
    def seed_command() -> None:
        """Seed 40 assets and 12 technicians into the database."""
        from scripts.seed import seed_database

        assets_n, techs_n = seed_database(app.extensions['session_factory'])
        print(f'Seeded {assets_n} assets and {techs_n} technicians.')

    return app

