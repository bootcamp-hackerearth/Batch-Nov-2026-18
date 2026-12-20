"""Assignment 1 Stretch: Batch routes using Day 23 ORM relationship (batch.trainees)."""

from typing import Any

from flask import Blueprint, request
from flask.typing import ResponseReturnValue
from sqlalchemy import select

from api.exceptions import BatchNotFoundError, RecordFormatError
from api.models.batch import Batch
from api.responses import success
from extensions import db

batches_bp = Blueprint('batches', __name__)


@batches_bp.route('', methods=['GET'])
def list_batches() -> ResponseReturnValue:
    rows = db.session.scalars(select(Batch).order_by(Batch.id)).all()
    return success(data=[b.to_dict() for b in rows])


@batches_bp.route('', methods=['POST'])
def create_batch() -> ResponseReturnValue:
    data: Any = request.get_json(silent=True)
    if not isinstance(data, dict) or not str(data.get('name', '')).strip():
        raise RecordFormatError('batch name is required')
    batch = Batch(name=str(data['name']).strip())
    db.session.add(batch)
    db.session.commit()
    return success(data=batch.to_dict(), message='created', code=201)


@batches_bp.route('/<int:batch_id>/trainees', methods=['GET'])
def get_batch_trainees(batch_id: int) -> ResponseReturnValue:
    batch = db.session.get(Batch, batch_id)
    if batch is None:
        raise BatchNotFoundError(f'batch {batch_id} not found')
    return success(data=[t.to_dict() for t in batch.trainees])
