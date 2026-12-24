"""Day 18 - Assignment 4: filtering and pagination on the list route."""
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


# GET /api/v1/trainees?status=passing&page=1&per_page=10  -> 200
# FILTER FIRST, then PAGINATE, so `total` is the filtered count.
@trainees_bp.route('', methods=['GET'])
def list_trainees():
    passing_only = request.args.get('status') == 'passing'
    page = max(request.args.get('page', default=1, type=int), 1)
    per_page = max(request.args.get('per_page', default=10, type=int), 1)

    filtered = [t for t in TRAINEES if t.score >= 60] if passing_only else TRAINEES   # 1. filter
    start = (page - 1) * per_page
    page_items = filtered[start:start + per_page]                                      # 2. paginate

    return jsonify({
        'status': 'success',
        'data': [t.to_dict() for t in page_items],
        'page': page,
        'per_page': per_page,
        'total': len(filtered),            # FILTERED count, not len(TRAINEES)
    }), 200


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
# FILTER-THEN-PAGINATE PROOF (recorded from demo_pagination.py)
# Test data: Alice 92, Bob 55, Carol 71, Dave 88  -> 3 passing (score >= 60)
# ---------------------------------------------------------------------------
# WRONG order (paginate first, then filter) with ?status=passing&per_page=1:
#   - total reports 4 (the whole store) although only 3 trainees match, so
#     `total` is misleading, and
#   - page 2 comes back EMPTY (it sliced Bob, who then got filtered out)
#     even though Carol and Dave still match on later pages.
# CORRECT order (filter first, then paginate): total = 3 (the FILTERED count)
# and every page holds a matching trainee until the results run out.
#
# --- WRONG order (paginate, then filter) ?status=passing&per_page=1 ---
# page 1         data=['Alice'] page=1 per_page=1 total=4
# page 2         data=[] page=2 per_page=1 total=4
# --- CORRECT order (filter, then paginate) ---
# page 1         data=['Alice'] page=1 per_page=1 total=3
# page 2         data=['Carol'] page=2 per_page=1 total=3
# page 3         data=['Dave'] page=3 per_page=1 total=3
# page 4         data=[] page=4 per_page=1 total=3
# --- no filter ---
# page 1         data=['Alice', 'Bob'] page=1 per_page=2 total=4
# page 2         data=['Carol', 'Dave'] page=2 per_page=2 total=4
