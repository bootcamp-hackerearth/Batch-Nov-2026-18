from flask import Flask
from api.config import Config
from api.db import db


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    from api import models
    from api.routes import api_bp

    app.register_blueprint(api_bp)
    return app
