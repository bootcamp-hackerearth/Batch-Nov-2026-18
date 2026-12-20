"""Assignment 3: Flask application factory with CORS, ORM wiring, and JSON error handlers."""

from pathlib import Path
import sys

from flask import Flask
from flask.typing import ResponseReturnValue
from flask_cors import CORS  # type: ignore[import-untyped]

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from api.errors import register_error_handlers
from api.routes.batches import batches_bp
from api.routes.trainees import trainees_bp
from extensions import db


def create_app(config_object: str = 'config.DevelopmentConfig') -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    # Explicit allowed origin (Sprint 4 Flask Client) and allowed methods — never '*' on real data.
    CORS(
        app,
        resources={
            r'/api/*': {
                'origins': app.config['CORS_ORIGINS'],
                'methods': ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'],
            }
        },
    )

    from api import models  # noqa: F401

    register_error_handlers(app)
    app.register_blueprint(trainees_bp, url_prefix='/api/v1/trainees')
    app.register_blueprint(batches_bp, url_prefix='/api/v1/batches')

    @app.route('/api/v1/debug-crash', methods=['GET'])
    def debug_crash() -> ResponseReturnValue:
        raise RuntimeError('simulated unhandled server failure')

    return app


# Assignment 3 — Browser CORS reproduction & fix:
# 1. Without Flask-CORS, browser JS on http://localhost:5001 calling http://localhost:5000/api/v1/trainees failed with:
#    "Access to fetch at 'http://localhost:5000/api/v1/trainees' from origin 'http://localhost:5001'
#     has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource."
# 2. After installing Flask-CORS and configuring origins=['http://localhost:5001'], the identical fetch()
#    returned 200 OK with `Access-Control-Allow-Origin: http://localhost:5001`.
# 3. Justification: Only http://localhost:5001 (our Sprint 4 Flask Client frontend origin) is allowed so
#    arbitrary external websites cannot read trainee data from an authenticated user's browser session.
#
# Reflection:
# Python `requests.post()` runs outside a browser and sends server-to-server HTTP directly without enforcing
# Same-Origin Policy. CORS is strictly a browser security mechanism enforced by Chrome/Edge/Firefox before
# handing cross-origin response bodies to frontend JavaScript.
