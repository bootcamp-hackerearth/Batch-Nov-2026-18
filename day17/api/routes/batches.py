from flask import Blueprint
from flask.typing import ResponseReturnValue

batches_bp = Blueprint('batches', __name__)


@batches_bp.route('', methods=['GET'])
def list_batches() -> ResponseReturnValue:
    return {'data': []}, 200


# Hitting GET /api/v1/batches does NOT trigger trainees_bp.before_request because
# Blueprint hooks apply only to routes registered on that specific Blueprint.
