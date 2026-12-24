from flask import Flask


def create_app(config_object: str = 'config.DevelopmentConfig') -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)

    @app.route('/', methods=['GET'])
    def index():
        return {'message': 'Trainee API is running'}, 200

    @app.route('/health', methods=['GET'])
    def health():
        return {'status': 'ok'}, 200

    prefix = app.config.get('API_PREFIX', '/api/v1')

    from api.routes.trainees import trainees_bp
    from api.routes.batches import batches_bp

    app.register_blueprint(trainees_bp, url_prefix=f'{prefix}/trainees')
    app.register_blueprint(batches_bp, url_prefix=f'{prefix}/batches')

    return app