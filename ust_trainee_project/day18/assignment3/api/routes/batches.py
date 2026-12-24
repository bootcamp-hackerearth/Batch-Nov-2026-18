from flask import Blueprint

batches_bp = Blueprint('batches', __name__)


@batches_bp.route('', methods=['GET'])                        # GET /api/v1/batches
def list_batches():
    return {'data': []}
