from dataclasses import dataclass, field
from datetime import datetime
import logging
from typing import Any

from flask import Blueprint, jsonify, request
from flask.typing import ResponseReturnValue

log = logging.getLogger(__name__)
trainees_bp = Blueprint('trainees', __name__)
hook_calls: list[str] = []


@dataclass
class Trainee:
    id: int
    name: str
    score: int
    joined: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict[str, Any]:
        return {'id': self.id, 'name': self.name, 'score': self.score, 'joined': self.joined.isoformat()}

    @classmethod
    def from_dict(cls, trainee_id: int, data: dict[str, Any]) -> 'Trainee':
        return cls(id=trainee_id, name=data['name'].strip(), score=data['score'])


TRAINEES: list[Trainee] = [Trainee(1, 'Alice', 92), Trainee(2, 'Bob', 55)]
_next_id = 3


def success(data: Any = None, message: str | None = None, code: int = 200, **meta: Any) -> ResponseReturnValue:
    body: dict[str, Any] = {'status': 'success', 'data': data, **meta}
    if message:
        body['message'] = message
    return jsonify(body), code


def failure(message: str, code: int = 400) -> ResponseReturnValue:
    return jsonify({'status': 'error', 'data': None, 'message': message}), code


def _validate_name(val: Any) -> str | None:
    if not isinstance(val, str) or not val.strip():
        return 'name must be a non-empty string'
    if len(val.strip()) > 50:
        return 'name must be at most 50 characters'
    return None


def _validate_score(val: Any) -> str | None:
    if isinstance(val, bool) or not isinstance(val, int):
        return f'score must be an integer, got {val!r}'
    if not 0 <= val <= 100:
        return f'score must be 0-100, got {val}'
    return None


def _validated_fields(data: Any, partial: bool = False, exclude_id: int | None = None) -> tuple[dict[str, Any] | None, tuple[str, int] | None]:
    if not isinstance(data, dict) or (partial and not data):
        msg = 'request body must be a non-empty JSON object' if partial else 'request body must be valid JSON'
        return None, (msg, 400)
    if not partial and ('name' not in data or 'score' not in data):
        return None, ('name and score are required fields', 400)

    updates: dict[str, Any] = {}
    if 'name' in data:
        if err := _validate_name(data['name']):
            return None, (err, 400)
        name = data['name'].strip()
        if any(t.id != exclude_id and t.name.lower() == name.lower() for t in TRAINEES):
            # 409 Conflict fits duplicate resource state better than 400 malformed syntax.
            return None, (f"trainee '{name}' already exists", 409)
        updates['name'] = name
    if 'score' in data:
        if err := _validate_score(data['score']):
            return None, (err, 400)
        updates['score'] = data['score']
    return updates, None


def validate_trainee_payload(data: Any) -> str | None:
    """Return an error message, or None if the full payload is valid."""
    _, err = _validated_fields(data, partial=False)
    return err[0] if err else None


def find_trainee(trainee_id: int) -> Trainee | None:
    return next((t for t in TRAINEES if t.id == trainee_id), None)


@trainees_bp.before_request
def log_trainee_request() -> None:
    entry = f'{request.method} {request.path}'
    hook_calls.append(entry)
    log.info(entry)


@trainees_bp.route('', methods=['GET'])
def list_trainees() -> ResponseReturnValue:
    # Filter -> sort -> paginate (paginating first would lie about 'total' once filtered).
    passing = request.args.get('status') == 'passing'
    sort_by = request.args.get('sort_by')
    page = max(1, request.args.get('page', default=1, type=int))
    per_page = max(1, request.args.get('per_page', default=10, type=int))

    filtered = [t for t in TRAINEES if t.score >= 60] if passing else list(TRAINEES)
    if sort_by == 'score':
        filtered.sort(key=lambda t: t.score, reverse=True)
    elif sort_by == 'name':
        filtered.sort(key=lambda t: t.name.lower())
    elif sort_by is not None:
        return failure('sort_by must be score or name', 400)

    items = filtered[(page - 1) * per_page : page * per_page]
    return success(data=[t.to_dict() for t in items], page=page, per_page=per_page, total=len(filtered))


@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id: int) -> ResponseReturnValue:
    trainee = find_trainee(trainee_id)
    return failure('trainee not found', 404) if trainee is None else success(data=trainee.to_dict())


@trainees_bp.route('', methods=['POST'])
def create_trainee() -> ResponseReturnValue:
    global _next_id
    updates, err = _validated_fields(request.get_json(silent=True))
    if err:
        return failure(*err)
    assert updates is not None

    trainee = Trainee.from_dict(_next_id, updates)
    TRAINEES.append(trainee)
    _next_id += 1
    return success(data=trainee.to_dict(), message='created', code=201)


@trainees_bp.route('/<int:trainee_id>', methods=['PUT', 'PATCH'])
def update_or_replace_trainee(trainee_id: int) -> ResponseReturnValue:
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', 404)
    is_patch = request.method == 'PATCH'
    updates, err = _validated_fields(request.get_json(silent=True), partial=is_patch, exclude_id=trainee_id)
    if err:
        return failure(*err)
    assert updates is not None

    for key, val in updates.items():
        setattr(trainee, key, val)
    return success(data=trainee.to_dict(), message='updated' if is_patch else 'replaced')


@trainees_bp.route('/<int:trainee_id>', methods=['DELETE'])
def delete_trainee(trainee_id: int) -> ResponseReturnValue:
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure('trainee not found', 404)
    TRAINEES.remove(trainee)
    return '', 204


@trainees_bp.route('/files/<path:filepath>', methods=['GET'])
def get_file(filepath: str) -> ResponseReturnValue:
    return success(data={'filepath': filepath})


# Assignment 1 (get_json & validation rules):
#   POST json={'name': 'Cara', 'score': 88} -> 201; POST with no body -> data=None -> 400 'request body must be valid JSON'
#   POST {} -> 400 'name and score are required fields'
#   POST {'name': '  ', 'score': 90} -> 400 'name must be a non-empty string'
#   POST {'name': 'A'*51, 'score': 90} -> 400 'name must be at most 50 characters'
#   POST {'name': 'Alice', 'score': '92'} -> 400 "score must be an integer, got '92'"
#   POST {'name': 'Alice', 'score': 200} -> 400 'score must be 0-100, got 200'
# Reflection (Boundary): Returning str | None avoids try/except boilerplate per route and cleanly turns boundary checks into 400 JSON errors.
#
# Assignment 2 (Envelope & Serialisation):
#   Success: {'status': 'success', 'data': {'id': 1, ...}, 'message': 'created'}
#   Error:   {'status': 'error', 'data': None, 'message': 'trainee not found'}
#   jsonify(TRAINEES[0]) -> TypeError: Object of type Trainee is not JSON serializable (fixed via .to_dict()).
# Reflection (to_dict): SQLAlchemy models expose the same fields, so routes calling t.to_dict() stay unchanged next week.
#
# Assignment 3 (PUT vs PATCH & Lookup):
#   PUT .../1 {'score': 85} -> 400 'name and score are required fields'
#   PATCH .../1 {'score': 85} -> 200 {'id': 1, 'name': 'Alice', 'score': 85, ...}
# Reflection (Lookup): Centralising find_trainee() means switching list scan to a DB query later happens in one place.
#
# Assignment 4 (Filter -> Paginate order):
#   Wrong order (paginate per_page=1 then filter) returns data=[] with total=2; fixed order returns total=1 (filtered count).
#   GET /trainees?status=passing&page=1&per_page=1 -> {'status': 'success', 'data': [...], 'page': 1, 'per_page': 1, 'total': 1}
# Reflection (total): If total ignored the filter, the UI would render empty extra page buttons after a narrow search.
