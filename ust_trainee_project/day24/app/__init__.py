
from flask import Flask, jsonify

from config import DevelopmentConfig
from app.extensions import db
from app.errors import register_error_handlers
from flask_cors import CORS

def create_app(config_object=DevelopmentConfig):
    app = Flask(__name__)

    app.config.from_object(config_object)

    db.init_app(app)

    register_error_handlers(app)

    from app.routes import trainees_bp
    app.register_blueprint(
        trainees_bp,
        url_prefix="/api/v1/trainees"
    )

    @app.route("/health")
    def health():
        return jsonify({
            "status": "success",
            "message": "API is running"
        })

    return app

# ASSIGNMENT 3 REFLECTION
#
# CORS is a browser security mechanism that controls whether
# a frontend from another origin can access an API.
#
# Python requests and Postman do not enforce CORS.
# Browsers enforce CORS when JavaScript makes cross-origin requests.
#
# Flask-CORS adds the required response headers.
#
# I allowed only http://localhost:5001 because that is
# the origin hosting my frontend test page.
#
# Using a wildcard origin would allow every origin,
# which is not appropriate for an API handling real data.