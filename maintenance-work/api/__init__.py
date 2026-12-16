"""Flask application factory for MFG-CP-06 Sprint 2 (S2-T12 to S2-T24)."""

from pathlib import Path
import sys

from flask import Flask
from flask.typing import ResponseReturnValue

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from db import get_session_factory, init_db


def create_app(database_url: str | None = None) -> Flask:
    """Create a configured Flask app backed by SQLAlchemy (SQLite or MySQL)."""
    app = Flask(__name__)
    engine = init_db(database_url)
    app.extensions['session_factory'] = get_session_factory(engine)

    from api.routes.breakdowns import breakdowns_bp
    from api.routes.reports import reports_bp
    from api.routes.work_orders import work_orders_bp

    app.register_blueprint(breakdowns_bp, url_prefix='/api/v1/breakdowns')
    app.register_blueprint(work_orders_bp, url_prefix='/api/v1/work-orders')
    app.register_blueprint(reports_bp, url_prefix='/api/v1/reports')

    @app.route('/health', methods=['GET'])
    def health() -> ResponseReturnValue:
        return {'status': 'ok'}, 200

    return app
