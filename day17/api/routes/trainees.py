import logging

from flask import Blueprint, request
from flask.typing import ResponseReturnValue

log = logging.getLogger(__name__)

trainees_bp = Blueprint('trainees', __name__)
hook_calls: list[str] = []


@trainees_bp.before_request
def log_trainee_request() -> None:
    """Log requests only for the trainees Blueprint."""
    entry = f'{request.method} {request.path}'
    hook_calls.append(entry)
    log.info(entry)


@trainees_bp.route('', methods=['GET'])
def list_trainees() -> ResponseReturnValue:
    status = request.args.get('status')
    return {'data': [], 'status_filter': status}, 200


@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id: int) -> ResponseReturnValue:
    return {'id': trainee_id}, 200


@trainees_bp.route('', methods=['POST'])
def create_trainee() -> ResponseReturnValue:
    return {'message': 'created'}, 201


@trainees_bp.route('/<int:trainee_id>', methods=['PUT'])
def replace_trainee(trainee_id: int) -> ResponseReturnValue:
    return {'id': trainee_id, 'message': 'updated'}, 200


@trainees_bp.route('/<int:trainee_id>', methods=['DELETE'])
def delete_trainee(trainee_id: int) -> ResponseReturnValue:
    return '', 204


# Stretch: <path:filepath> matches slashes (e.g. '2026/dec/report.pdf'), unlike <string:...>
@trainees_bp.route('/files/<path:filepath>', methods=['GET'])
def get_file(filepath: str) -> ResponseReturnValue:
    return {'filepath': filepath}, 200


# Proof of automatic 405:
# DELETE /api/v1/trainees --> 405 Method Not Allowed (DELETE is only allowed on /<int:trainee_id>)
#
# Proof of url_for prefix insulation:
# url_for('trainees.get_trainee', trainee_id=7) with v1 prefix --> '/api/v1/trainees/7'
# url_for('trainees.get_trainee', trainee_id=7) with v2 prefix --> '/api/v2/trainees/7'
#
# Reflection (Routing):
# Putting status='active' in ?status=active keeps the URL identifying the /trainees collection
# resource while using the query string as an optional filter, instead of making 'active' look
# like a specific trainee ID under /trainees/active.
#
# Reflection (Blueprints & url_for):
# Renaming the resource path from /trainees to /learners in register_blueprint() would silently
# break hardcoded '/api/v1/trainees/7' strings everywhere, whereas url_for('trainees.get_trainee',
# trainee_id=7) updates automatically.
