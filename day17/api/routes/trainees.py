import logging

from flask import Blueprint, request
from flask.typing import ResponseReturnValue

log = logging.getLogger(__name__)
trainees_bp = Blueprint('trainees', __name__)
hook_calls: list[str] = []


@trainees_bp.before_request
def log_trainee_request() -> None:
    entry = f'{request.method} {request.path}'
    hook_calls.append(entry)
    log.info(entry)


@trainees_bp.route('', methods=['GET'])
def list_trainees() -> ResponseReturnValue:
    return {'data': [], 'status_filter': request.args.get('status')}, 200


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


@trainees_bp.route('/files/<path:filepath>', methods=['GET'])  # Stretch: matches '/' in paths
def get_file(filepath: str) -> ResponseReturnValue:
    return {'filepath': filepath}, 200


# Reflection (Routing): ?status=active keeps /trainees as the collection URL instead of making 'active' look like an ID.
# Reflection (url_for): Renaming /trainees -> /learners breaks hardcoded paths silently, whereas url_for('trainees.get_trainee', trainee_id=7) updates cleanly.
