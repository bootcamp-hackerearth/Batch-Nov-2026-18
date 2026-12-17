import os
from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_cors import CORS
from .config import CONFIG_MAP, DevConfig
from .extensions import db
from .routes import api_bp
from .services import ServiceError


def create_app(config_object=None) -> Flask:
  load_dotenv()
  app = Flask(__name__)

  if config_object is None:
    env_name = (os.getenv("FLASK_ENV") or "development").lower()
    resolved_config = CONFIG_MAP.get(env_name, DevConfig)
  elif isinstance(config_object, str):
    resolved_config = CONFIG_MAP.get(config_object.lower(), DevConfig)
  else:
    resolved_config = config_object

  app.config.from_object(resolved_config)
  if hasattr(resolved_config, "init_app_config"):
    resolved_config.init_app_config(app)

  CORS(app, resources={r"/api/*": {"origins": "http://localhost:5001"}})
  db.init_app(app)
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