from dataclasses import dataclass, field
from datetime import datetime

from flask import Blueprint, jsonify, request

trainees_bp = Blueprint('trainees', __name__)


@dataclass
class Trainee:
    id: int
    name: str
    score: int
    joined: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {'id': self.id, 'name': self.name, 'score': self.score,
                'joined': self.joined.isoformat()}


TRAINEES: list[Trainee] = [Trainee(1, 'Alice', 92), Trainee(2, 'Bob', 55)]
_next_id = 3


def find_trainee(trainee_id: int) -> Trainee | None:
    """The ONE place that looks a trainee up - used by all four id-based routes."""
    return next((t for t in TRAINEES if t.id == trainee_id), None)


def success(data=None, message=None, code=200):
    body = {'status': 'success', 'data': data}
    if message:
        body['message'] = message
    return jsonify(body), code


def failure(message: str, code: int = 400):
    return jsonify({'status': 'error', 'data': None, 'message': message}), code


def validate_trainee_payload(data: dict | None) -> str | None:
    if data is None:
        return 'request body must be valid JSON'
    if 'name' not in data or 'score' not in data:
        return 'name and score are required fields'
    if not isinstance(data['name'], str) or not data['name'].strip():
        return 'name must be a non-empty string'
    if not isinstance(data['score'], int):
        return 'score must be an integer'
    if not 0 <= data['score'] <= 100:
        return f"score must be 0-100, got {data['score']}"
    return None


# GET /api/v1/trainees  -> 200
@trainees_bp.route('', methods=['GET'])
def list_trainees():
    return success(data=[t.to_dict() for t in TRAINEES])


# GET /api/v1/trainees/<id>  -> 200 / 404
@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', 404)
    return success(data=trainee.to_dict())


# POST /api/v1/trainees  -> 201 / 400
@trainees_bp.route('', methods=['POST'])
def create_trainee():
    global _next_id
    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return failure(error, 400)
    trainee = Trainee(_next_id, data['name'], data['score'])
    TRAINEES.append(trainee)
    _next_id += 1
    return success(data=trainee.to_dict(), message='created', code=201)


# PUT /api/v1/trainees/<id>  -> 200 / 400 / 404   (FULL payload required)
@trainees_bp.route('/<int:trainee_id>', methods=['PUT'])
def replace_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', 404)
    data = request.get_json(silent=True)
    error = validate_trainee_payload(data)
    if error:
        return failure(error, 400)
    trainee.name, trainee.score = data['name'], data['score']
    return success(data=trainee.to_dict(), message='replaced')


# PATCH /api/v1/trainees/<id>  -> 200 / 400 / 404   (only supplied fields)
@trainees_bp.route('/<int:trainee_id>', methods=['PATCH'])
def update_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', 404)
    data = request.get_json(silent=True) or {}

    # validate ONLY what was supplied, and before changing anything
    if 'name' in data and (not isinstance(data['name'], str) or not data['name'].strip()):
        return failure('name must be a non-empty string', 400)
    if 'score' in data and (not isinstance(data['score'], int) or not 0 <= data['score'] <= 100):
        return failure(f"score must be 0-100, got {data['score']}", 400)

    if 'name' in data:
        trainee.name = data['name']
    if 'score' in data:
        trainee.score = data['score']
    return success(data=trainee.to_dict(), message='updated')


# DELETE /api/v1/trainees/<id>  -> 204 (no body) / 404
@trainees_bp.route('/<int:trainee_id>', methods=['DELETE'])
def delete_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', 404)
    TRAINEES.remove(trainee)
    return '', 204


# ---------------------------------------------------------------------------
# PUT vs PATCH with the SAME partial body {"score": 85}  (recorded from demo_crud.py)
# ---------------------------------------------------------------------------
# PUT re-validates the FULL payload -> 400 because 'name' is missing.
# PATCH validates only what was supplied -> 200, name unchanged, score now 85.
#
# --- SAME partial body {"score": 85} to PUT and PATCH on trainee 1 ---
# PUT   /trainees/1 {score: 85}      -> 400 {'data': None, 'message': 'name and score are required fields', 'status': 'error'}
# PATCH /trainees/1 {score: 85}      -> 200 {'data': {'id': 1, 'joined': '2026-12-10T04:18:46.786417', 'name': 'Alice', 'score': 85}, 'message': 'updated', 'status': 'success'}
