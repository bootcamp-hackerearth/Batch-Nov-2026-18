import os
from typing import Optional

from flask import Flask, jsonify
from flask_cors import CORS
from flask_migrate import Migrate

from .database import db
from .errors import ServiceError
from .routes import api_bp

migrate = Migrate()


def create_app(config_name: Optional[str] = None) -> Flask:
  app = Flask(__name__)

  env = (config_name or os.getenv("FLASK_ENV") or "development").lower()
  if env in {"testing", "test"}:
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "TEST_DATABASE_URL",
        "mysql+pymysql://root@127.0.0.1:3306/mfg_cp06_test_db",
    )
    app.config["TESTING"] = True
  else:
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root@127.0.0.1:3306/mfg_cp06_db",
    )

  app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
  app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-only-insecure-key")

  CORS(app)
  db.init_app(app)
  migrate.init_app(app, db)
  app.register_blueprint(api_bp)

  @app.errorhandler(ServiceError)
  def handle_service_error(err: ServiceError):
    return jsonify({"error": err.message}), err.status_code

  for code in (400, 404, 409, 422):

    @app.errorhandler(code)
    def handle_http_error(err, status_code=code):
      message = getattr(err, "description", None) or str(err)
      return jsonify({"error": message}), status_code

  return app