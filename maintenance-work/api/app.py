import os
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask
from flask_migrate import Migrate
from flask.json.provider import DefaultJSONProvider
from api.database import db, url
from api import models
from api.routes import api

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
migrate = Migrate()

class CustomJSONProvider(DefaultJSONProvider):
    sort_keys = False

def create_app():
    app = Flask(__name__)
    app.json = CustomJSONProvider(app)

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-key-change-me")
    app.config["SQLALCHEMY_DATABASE_URI"] = url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    migrate.init_app(app, db)
    app.register_blueprint(api)

    return app
