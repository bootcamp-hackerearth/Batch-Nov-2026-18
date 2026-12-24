from flask import Flask


def create_app(config_object: str = 'config.DevelopmentConfig') -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)

    # Blueprints are imported and registered INSIDE the factory
    from api.routes.trainees import trainees_bp
    from api.routes.batches import batches_bp

    app.register_blueprint(trainees_bp, url_prefix='/api/v1/trainees')
    app.register_blueprint(batches_bp, url_prefix='/api/v1/batches')

    return app
