"""Assignment 1: Trainee CRUD routes wired to SQLAlchemy ORM (MySQL/SQLite)."""

from typing import Any

from flask import Blueprint, jsonify, request
from flask.typing import ResponseReturnValue
from sqlalchemy import select

from api.exceptions import (
    BatchNotFoundError,
    RecordFormatError,
    ScoreRangeError,
    TraineeNotFoundError,
)
from api.models.batch import Batch
from api.models.trainee import Trainee
from api.responses import success
from extensions import db

trainees_bp = Blueprint('trainees', __name__)


def _parse_json_dict() -> dict[str, Any]:
    data: Any = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise RecordFormatError('request body must be valid JSON')
    return data


def _validate_score(raw: Any) -> int:
    if isinstance(raw, bool) or not isinstance(raw, int) or not (0 <= raw <= 100):
        raise ScoreRangeError(raw)
    return raw


@trainees_bp.route('', methods=['GET'])
def list_trainees() -> ResponseReturnValue:
    stmt = select(Trainee).order_by(Trainee.id)
    if request.args.get('status') == 'passing':
        stmt = stmt.where(Trainee.score >= 60)

    page = max(1, request.args.get('page', default=1, type=int))
    per_page = max(1, min(100, request.args.get('per_page', default=10, type=int)))
    stmt = stmt.limit(per_page).offset((page - 1) * per_page)
    rows = db.session.execute(stmt).scalars().all()
    return jsonify({
        'status': 'success',
        'data': [t.to_dict() for t in rows],
        'page': page,
        'per_page': per_page,
    }), 200


@trainees_bp.route('/<int:trainee_id>', methods=['GET'])
def get_trainee(trainee_id: int) -> ResponseReturnValue:
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError(f'trainee {trainee_id} not found')
    return success(data=trainee.to_dict())


@trainees_bp.route('', methods=['POST'])
def create_trainee() -> ResponseReturnValue:
    data = _parse_json_dict()
    for field in ('name', 'email', 'score', 'batch_id'):
        if field not in data:
            raise RecordFormatError(f'missing required field: {field}')

    name = str(data['name']).strip()
    email = str(data['email']).strip()
    if not name or not email:
        raise RecordFormatError('name and email cannot be empty')
    score = _validate_score(data['score'])
    batch_id = int(data['batch_id'])
    if db.session.get(Batch, batch_id) is None:
        raise BatchNotFoundError(f'batch {batch_id} not found')

    new_trainee = Trainee(name=name, email=email, score=score, batch_id=batch_id)
    db.session.add(new_trainee)
    db.session.commit()
    return success(data=new_trainee.to_dict(), message='created', code=201)


@trainees_bp.route('/<int:trainee_id>', methods=['PUT', 'PATCH'])
def update_trainee(trainee_id: int) -> ResponseReturnValue:
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError(f'trainee {trainee_id} not found')

    data = _parse_json_dict()
    if request.method == 'PUT':
        for field in ('name', 'email', 'score', 'batch_id'):
            if field not in data:
                raise RecordFormatError(f'missing required field: {field}')

    if 'name' in data:
        clean_name = str(data['name']).strip()
        if not clean_name:
            raise RecordFormatError('name cannot be empty')
        trainee.name = clean_name
    if 'email' in data:
        clean_email = str(data['email']).strip()
        if not clean_email:
            raise RecordFormatError('email cannot be empty')
        trainee.email = clean_email
    if 'score' in data:
        trainee.score = _validate_score(data['score'])
    if 'batch_id' in data:
        new_batch_id = int(data['batch_id'])
        if db.session.get(Batch, new_batch_id) is None:
            raise BatchNotFoundError(f'batch {new_batch_id} not found')
        trainee.batch_id = new_batch_id

    db.session.commit()
    return success(data=trainee.to_dict(), message='updated')


@trainees_bp.route('/<int:trainee_id>', methods=['DELETE'])
def delete_trainee(trainee_id: int) -> ResponseReturnValue:
    trainee = db.session.get(Trainee, trainee_id)
    if trainee is None:
        raise TraineeNotFoundError(f'trainee {trainee_id} not found')
    db.session.delete(trainee)
    db.session.commit()
    return '', 204


# Persistence Evidence (Assignment 1):
# - Day 18 (in-memory TRAINEES list): POST created id=4, but restarting Flask lost id=4 on next GET.
# - Day 24 (ORM + database): POST -> 201 {"id": 1, "name": "Alice"}; after server restart,
#   GET /api/v1/trainees/1 still returns 200 {"id": 1, "name": "Alice"} from the database.
#
# Reflection:
# Every route's URL path, HTTP methods, field validation, JSON envelope structure, and status codes
# stayed identical during wiring. Only the storage calls changed (in-memory lookup/append -> db.session),
# proving Day 18's route design cleanly separated HTTP logic from persistence.
