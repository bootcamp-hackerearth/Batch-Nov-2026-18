
from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

from database import database_url
from models import Base
from flask_cors import CORS
import os

db = SQLAlchemy(metadata=Base.metadata)
migrate = Migrate()


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

    CORS(app)
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        database_url.render_as_string(hide_password=False)
    )

    db.init_app(app)
    migrate.init_app(app, db)

    from .routes import api
    app.register_blueprint(api)

    return app
