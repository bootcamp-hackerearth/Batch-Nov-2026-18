from flask import Flask
from flask.typing import ResponseReturnValue

from config import ConfigError


def create_app(config_object: str = 'config.DevelopmentConfig') -> Flask:
    """Create and configure a fresh Flask app instance."""
    app = Flask(__name__)
    app.config.from_object(config_object)

    if config_object.endswith('ProductionConfig') and not app.config.get('DATABASE_URL'):
        raise ConfigError('Missing required environment variable: DATABASE_URL')

    # Stretch: configurable prefix read from Config.API_PREFIX
    prefix = str(app.config.get('API_PREFIX', '/api/v1')).rstrip('/')
    from api.routes.batches import batches_bp
    from api.routes.trainees import trainees_bp

    app.register_blueprint(trainees_bp, url_prefix=f'{prefix}/trainees')
    app.register_blueprint(batches_bp, url_prefix=f'{prefix}/batches')

    @app.route('/health', methods=['GET'])
    def health() -> ResponseReturnValue:
        return {'status': 'ok'}, 200

    return app


# Notes: `flask run --debug` reloads on save; without `--debug`, restart is manual.
# Reflection: Independent create_app() calls let pytest fixtures use TestConfig without touching dev config or leaking state.
