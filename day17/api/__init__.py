from flask import Flask
from flask.typing import ResponseReturnValue

from config import ConfigError


def create_app(config_object: str = 'config.DevelopmentConfig') -> Flask:
    """Build and configure a fresh Flask application instance."""
    app = Flask(__name__)
    app.config.from_object(config_object)

    if config_object.endswith('ProductionConfig') and not app.config.get('DATABASE_URL'):
        raise ConfigError('Missing required environment variable: DATABASE_URL')

    # Stretch (Assignment 4): read shared API_PREFIX from config instead of hardcoding '/api/v1'
    api_prefix = str(app.config.get('API_PREFIX', '/api/v1')).rstrip('/')

    from api.routes.batches import batches_bp
    from api.routes.trainees import trainees_bp

    app.register_blueprint(trainees_bp, url_prefix=f'{api_prefix}/trainees')
    app.register_blueprint(batches_bp, url_prefix=f'{api_prefix}/batches')

    # Stretch (Assignment 1): explicit 200 health endpoint
    @app.route('/health', methods=['GET'])
    def health() -> ResponseReturnValue:
        return {'status': 'ok'}, 200

    return app


# Assignment 1 notes:
# - With `flask run --debug`, editing a Python file triggers automatic reloader restart.
# - Without `--debug`, saving a file does NOT reload the running server until manual restart.
#
# Proof of independent app instances:
# dev_app = create_app('config.DevelopmentConfig')  -> dev_app.config['DEBUG'] is True, TESTING is False
# test_app = create_app('config.TestConfig')        -> test_app.config['TESTING'] is True, DEBUG is False
#
# Reflection:
# Independent create_app() instances matter for pytest fixtures: every test can call
# create_app('config.TestConfig') and app.test_client() without touching development config
# or leaking state from earlier tests.
