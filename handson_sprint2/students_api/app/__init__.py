"""Flask application factory, JSON error handlers, and CORS setup (S2-T02, S2-T05, S2-T08)."""

from flask import Flask, jsonify
from flask.typing import ResponseReturnValue
from flask_cors import CORS  # type: ignore[import-untyped]

from config import Config, DevelopmentConfig


def create_app(config_class: type[Config] = DevelopmentConfig) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)
    CORS(app, resources={r'/api/*': {'origins': app.config['CORS_ORIGINS']}})

    from app.routes.students import reset_store, students_bp

    reset_store()
    app.register_blueprint(students_bp, url_prefix='/api/students')

    @app.route('/hello', methods=['GET'])
    def hello() -> ResponseReturnValue:
        return jsonify({'message': 'Hello from Flask!'}), 200

    @app.errorhandler(400)
    def handle_bad_request(err: Exception) -> ResponseReturnValue:
        return jsonify({'error': str(err)}), 400

    @app.errorhandler(404)
    def handle_not_found(err: Exception) -> ResponseReturnValue:
        return jsonify({'error': 'Resource not found'}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(err: Exception) -> ResponseReturnValue:
        return jsonify({'error': 'Method not allowed'}), 405

    @app.errorhandler(500)
    def handle_server_error(err: Exception) -> ResponseReturnValue:
        return jsonify({'error': 'Internal server error'}), 500

    return app
