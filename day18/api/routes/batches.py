from flask import Blueprint
from flask.typing import ResponseReturnValue

batches_bp = Blueprint('batches', __name__)


@batches_bp.route('', methods=['GET'])
def list_batches() -> ResponseReturnValue:
    return {'data': []}, 200


# Scoped hook proof: GET /api/v1/batches does NOT run trainees_bp.before_request.
