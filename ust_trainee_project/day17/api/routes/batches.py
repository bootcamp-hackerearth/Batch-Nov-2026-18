from flask import Blueprint

batches_bp = Blueprint('batches', __name__)


@batches_bp.route('', methods=['GET'])
def list_batches():
    return {'data': [], 'resource': 'batches'}, 200


# Hook isolation proof (Assignment 4):
# Hitting GET /api/v1/batches does NOT print '[trainees_bp] GET /api/v1/batches'
# in the server terminal because before_request is scoped strictly to trainees_bp.