import os
from flask import Flask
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
    return app
