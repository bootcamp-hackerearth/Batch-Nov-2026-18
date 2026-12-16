import os
from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException
from api.config import CONFIG_BY_NAME
from api.db import db, migrate


def create_app(config_name=None, test_config=None):
    app = Flask(__name__)
    env = config_name or os.getenv("FLASK_ENV", "development")
    app.config.from_object(CONFIG_BY_NAME[env])
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    from api import models
    from api.routes import breakdowns_bp, reports_bp, work_orders_bp

    migrate.init_app(app, db)
    app.register_blueprint(breakdowns_bp)
    app.register_blueprint(work_orders_bp)
    app.register_blueprint(reports_bp)

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        return jsonify({"error": err.description}), err.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(_err):
        return jsonify({"error": "internal server error"}), 500

    @app.after_request
    def add_cors_headers(response):
        response.headers["Access-Control-Allow-Origin"] = app.config["CORS_ORIGIN"]
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
        return response

    return app
