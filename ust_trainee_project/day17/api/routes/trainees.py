from flask import Blueprint, request

trainees_bp = Blueprint('trainees', __name__)


@trainees_bp.before_request
def log_trainee_request():
    """Runs ONLY for routes registered on trainees_bp."""
    print(f'[trainees_bp] {request.method} {request.path}')


@trainees_bp.route('', methods=['GET'])
def list_trainees():
    status = request.args.get('status')
    return {'data': [], 'status_filter': status}, 200


@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id: int):
    return {'id': trainee_id}, 200


@trainees_bp.route('', methods=['POST'])
def create_trainee():
    return {'message': 'created'}, 201


@trainees_bp.route('/<int:trainee_id>', methods=['PUT'])
def replace_trainee(trainee_id: int):
    return {'id': trainee_id, 'message': 'replaced'}, 200


@trainees_bp.route('/<int:trainee_id>', methods=['DELETE'])
def delete_trainee(trainee_id: int):
    print(f'Deleting trainee {trainee_id}')
    return '', 204


# Automatic 405 proof (Assignment 3):
# Command: curl -i -X DELETE http://127.0.0.1:5000/api/v1/trainees
# Result: HTTP/1.1 405 METHOD NOT ALLOWED (DELETE is not in methods=['GET'] / ['POST'])

# Reflection (Assignment 3):
# Putting status='active' in the query string (?status=active) keeps the URL path
# focused on identifying the resource (/trainees), while query parameters filter
# that collection. A path like /trainees/active would make "active" look like a
# specific trainee's ID rather than a filter.