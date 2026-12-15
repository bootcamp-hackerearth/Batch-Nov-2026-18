"""S2-T12, S2-T15, S2-T18: Work Order list, assign, start, parts, and complete routes."""

from decimal import Decimal
from typing import Any

from flask import Blueprint, current_app, jsonify, request
from flask.typing import ResponseReturnValue
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db_models import AssetModel, PartIssueModel, RepairRecordModel, TechnicianModel, WorkOrderModel
from errors import (
    InvalidTransitionError,
    LockoutRequiredError,
    NoTechnicianError,
    RepairRecordError,
    ValidationError,
)
from workorders.dispatch import assign_technician
from workorders.lifecycle import transition_status
from workorders.lockout import start_work
from workorders.repair import close_work_order, complete_work_order

work_orders_bp = Blueprint('work_orders', __name__)


def _get_wo_or_404(db: Session, wo_id: str) -> tuple[WorkOrderModel | None, ResponseReturnValue | None]:
    wo = db.get(WorkOrderModel, wo_id)
    if wo is None:
        return None, (jsonify({'error': f'work order {wo_id!r} not found'}), 404)
    return wo, None


@work_orders_bp.route('', methods=['GET'])
def list_work_orders() -> ResponseReturnValue:
    status = request.args.get('status')
    priority = request.args.get('priority')

    session_factory = current_app.extensions['session_factory']
    with session_factory() as db:
        stmt = select(WorkOrderModel)
        if status:
            stmt = stmt.where(WorkOrderModel.status == status)
        if priority:
            stmt = stmt.where(WorkOrderModel.priority == priority)
        rows = db.scalars(stmt.order_by(WorkOrderModel.due_by)).all()
        return jsonify([wo.to_dict() for wo in rows]), 200


@work_orders_bp.route('/<wo_id>/assign', methods=['POST'])
def assign_work_order(wo_id: str) -> ResponseReturnValue:
    body: Any = request.get_json(silent=True) or {}
    if not isinstance(body, dict):
        return jsonify({'error': 'request body must be a JSON object'}), 400

    session_factory = current_app.extensions['session_factory']
    with session_factory() as db:
        wo, err = _get_wo_or_404(db, wo_id)
        if err or wo is None:
            return err  # type: ignore[return-value]

        requested_id = body.get('tech_id')
        if requested_id is not None:
            tech = db.get(TechnicianModel, str(requested_id))
            if tech is None or tech.absent or wo.skill_required not in tech.skills:
                return jsonify({'error': f'technician {requested_id!r} is not qualified or available'}), 409
            try:
                transition_status(wo, 'assigned')
            except InvalidTransitionError as exc:
                return jsonify({'error': str(exc)}), 409
            wo.technician_id = tech.tech_id
            db.commit()
            return jsonify({'technician_id': tech.tech_id}), 200

        asset = db.get(AssetModel, wo.asset_id)
        techs = list(db.scalars(select(TechnicianModel)).all())
        counts = dict(
            db.execute(
                select(WorkOrderModel.technician_id, func.count())
                .where(WorkOrderModel.technician_id.is_not(None))
                .where(WorkOrderModel.status.in_(['assigned', 'in_progress', 'waiting_parts']))
                .group_by(WorkOrderModel.technician_id)
            ).all()
        )
        try:
            chosen = assign_technician(wo, asset, techs, counts, current_shift=str(body.get('current_shift', 'A')))
        except (NoTechnicianError, InvalidTransitionError) as exc:
            return jsonify({'error': str(exc)}), 409

        db.commit()
        return jsonify({'technician_id': chosen.tech_id}), 200


@work_orders_bp.route('/<wo_id>/start', methods=['POST'])
def start_work_order(wo_id: str) -> ResponseReturnValue:
    body: Any = request.get_json(silent=True)
    if not isinstance(body, dict) or 'lock_out_confirmed' not in body:
        return jsonify({'error': 'lock_out_confirmed is required'}), 400

    session_factory = current_app.extensions['session_factory']
    with session_factory() as db:
        wo, err = _get_wo_or_404(db, wo_id)
        if err or wo is None:
            return err  # type: ignore[return-value]
        asset = db.get(AssetModel, wo.asset_id)
        try:
            start_work(wo, asset, bool(body['lock_out_confirmed']), body.get('lock_number'))
        except LockoutRequiredError as exc:
            return jsonify({'error': str(exc)}), 422
        except InvalidTransitionError as exc:
            return jsonify({'error': str(exc)}), 409

        db.commit()
        return jsonify({'status': wo.status}), 200


@work_orders_bp.route('/<wo_id>/parts', methods=['POST'])
def add_work_order_part(wo_id: str) -> ResponseReturnValue:
    body: Any = request.get_json(silent=True)
    if not isinstance(body, dict) or any(k not in body for k in ('part_no', 'qty', 'unit_cost')):
        return jsonify({'error': 'part_no, qty, and unit_cost are required'}), 400

    qty, unit_cost = body['qty'], body['unit_cost']
    part_no = str(body['part_no']).strip()
    if not part_no:
        return jsonify({'error': 'part_no cannot be empty'}), 422
    if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1:
        return jsonify({'error': 'qty must be a whole integer of 1 or more'}), 422
    if isinstance(unit_cost, bool) or not isinstance(unit_cost, (int, float)) or unit_cost < 0:
        return jsonify({'error': 'unit_cost must be 0 or more'}), 422

    session_factory = current_app.extensions['session_factory']
    with session_factory() as db:
        wo, err = _get_wo_or_404(db, wo_id)
        if err or wo is None:
            return err  # type: ignore[return-value]
        if wo.status not in {'in_progress', 'waiting_parts'}:
            return jsonify({'error': f'cannot issue parts while status is {wo.status!r}'}), 409

        part = PartIssueModel(
            wo_id=wo.wo_id,
            part_no=part_no,
            qty=qty,
            unit_cost=Decimal(str(unit_cost)),
        )
        db.add(part)
        db.commit()
        return jsonify({'part_issue_id': part.id}), 201


@work_orders_bp.route('/<wo_id>/complete', methods=['POST'])
def complete_wo(wo_id: str) -> ResponseReturnValue:
    body: Any = request.get_json(silent=True)
    if not isinstance(body, dict) or 'action_taken' not in body:
        return jsonify({'error': 'action_taken is required'}), 400

    session_factory = current_app.extensions['session_factory']
    with session_factory() as db:
        wo, err = _get_wo_or_404(db, wo_id)
        if err or wo is None:
            return err  # type: ignore[return-value]
        try:
            complete_work_order(wo, str(body['action_taken']))
        except InvalidTransitionError as exc:
            return jsonify({'error': str(exc)}), 409
        except ValidationError as exc:
            return jsonify({'error': str(exc)}), 422

        db.commit()
        return jsonify({'status': wo.status}), 200


@work_orders_bp.route('/<wo_id>/close', methods=['POST'])
def close_wo(wo_id: str) -> ResponseReturnValue:
    body: Any = request.get_json(silent=True)
    if not isinstance(body, dict) or any(k not in body for k in ('cause_code', 'downtime_min')):
        return jsonify({'error': 'cause_code and downtime_min are required'}), 400

    downtime_min = body['downtime_min']
    if isinstance(downtime_min, bool) or not isinstance(downtime_min, int):
        return jsonify({'error': 'downtime_min must be a whole integer'}), 422

    session_factory = current_app.extensions['session_factory']
    with session_factory() as db:
        wo, err = _get_wo_or_404(db, wo_id)
        if err or wo is None:
            return err  # type: ignore[return-value]
        asset = db.get(AssetModel, wo.asset_id)
        if asset is None:
            return jsonify({'error': f'asset {wo.asset_id!r} not found'}), 404

        action_taken = body.get('action_taken')
        if action_taken is None:
            action_taken = wo.action_taken or ''
        closed_by = body.get('closed_by') or wo.technician_id or 'technician'
        root_cause = body.get('root_cause_text')

        record = RepairRecordModel(
            wo_id=wo.wo_id,
            cause_code=str(body['cause_code']),
            action_taken=str(action_taken),
            downtime_min=downtime_min,
            root_cause_text=str(root_cause) if root_cause is not None else None,
            closed_by=str(closed_by),
        )
        try:
            close_work_order(wo, asset, record)
        except InvalidTransitionError as exc:
            return jsonify({'error': str(exc)}), 409
        except (RepairRecordError, ValidationError) as exc:
            return jsonify({'error': str(exc)}), 422

        db.add(record)
        db.commit()
        return jsonify({'status': wo.status}), 200
