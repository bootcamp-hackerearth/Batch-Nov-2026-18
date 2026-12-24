"""Day 18 - Assignment 2: envelope helpers + dataclass model with to_dict()."""
from dataclasses import dataclass, field
from datetime import datetime

from flask import Blueprint, jsonify, request

trainees_bp = Blueprint('trainees', __name__)


# ---------------------------------------------------------------------------
# Task 2: the model. to_dict() returns only JSON-safe types.
# ---------------------------------------------------------------------------
@dataclass
class Trainee:
    id: int
    name: str
    score: int
    joined: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'score': self.score,
            'joined': self.joined.isoformat(),      # datetime -> ISO 8601 string
        }


TRAINEES: list[Trainee] = [Trainee(1, 'Alice', 92), Trainee(2, 'Bob', 55)]
_next_id = 3


def find_trainee(trainee_id: int) -> Trainee | None:
    return next((t for t in TRAINEES if t.id == trainee_id), None)


# ---------------------------------------------------------------------------
# Task 1: the envelope - {status, data, message}
# ---------------------------------------------------------------------------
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


@trainees_bp.route('', methods=['GET'])
def list_trainees():
    return success(data=[t.to_dict() for t in TRAINEES])


@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id: int):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', 404)
    return success(data=trainee.to_dict())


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


# ---------------------------------------------------------------------------
# PROOFS (recorded output of demo_envelope.py)
# ---------------------------------------------------------------------------
# NOTE: `message` is optional on success (the helper only adds it when given),
# so the three keys are always status + data, plus message whenever there is
# something to say. Errors always carry all three.
#
# Flask 3's jsonify() already serialises dataclasses (via dataclasses.asdict),
# so it does NOT raise the TypeError the notes describe - but it renders
# datetime as an RFC 822 string ('Thu, 10 Dec 2026 ... GMT'), not ISO 8601.
# The TypeError shows up with the plain json module (json.dumps). Either way,
# to_dict() is used in every route so the output format is explicit and stable.
#
# --- Task 1: same envelope keys on success and error ---
# SUCCESS 201 {"data": {"id": 3, "joined": "2026-12-10T04:18:30.629403", "name": "Carol", "score": 71}, "message": "created", "status": "success"}
# ERROR   400 {"data": null, "message": "score must be 0-100, got 500", "status": "error"}
# same keys? True
# --- Task 2: serialising the dataclass ---
# json.dumps(TRAINEES[0]) -> TypeError: Object of type Trainee is not JSON serializable
# jsonify(TRAINEES[0]) (Flask 3 handles dataclasses itself) -> {'id': 1, 'joined': 'Thu, 10 Dec 2026 04:18:30 GMT', 'name': 'Alice', 'score': 92}
# to_dict()               -> {'id': 1, 'name': 'Alice', 'score': 92, 'joined': '2026-12-10T04:18:30.486441'}
# GET /trainees/1 (route) -> {'data': {'id': 1, 'joined': '2026-12-10T04:18:30.486441', 'name': 'Alice', 'score': 92}, 'status': 'success'}
