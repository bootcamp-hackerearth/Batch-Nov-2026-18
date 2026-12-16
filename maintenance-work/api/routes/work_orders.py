"""Work order routes: list, assign, start (LOTO), parts, complete, and close."""

from decimal import Decimal
from typing import Any

from flask import Blueprint, current_app, jsonify, request
from flask.typing import ResponseReturnValue
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db_models import AssetModel, PartIssueModel, RepairRecordModel, TechnicianModel, WorkOrderModel
from errors import InvalidTransitionError, MaintenanceError, NoTechnicianError
from workorders.dispatch import assign_technician
from workorders.lifecycle import transition_status
from workorders.lockout import start_work
from workorders.repair import close_work_order, complete_work_order

work_orders_bp = Blueprint('work_orders', __name__)


def _db() -> Session:
    return current_app.extensions['session_factory']()


def _json_body(*required: str) -> tuple[dict[str, Any] | None, ResponseReturnValue | None]:
    body: Any = request.get_json(silent=True)
    if not isinstance(body, dict) or any(k not in body for k in required):
        msg = f"{', '.join(required)} required" if required else 'request body must be a JSON object'
        return None, (jsonify({'error': msg}), 400)
    return body, None


def _get_wo_or_404(db: Session, wo_id: str) -> tuple[WorkOrderModel | None, ResponseReturnValue | None]:
    wo = db.get(WorkOrderModel, wo_id)
    if wo is None:
        return None, (jsonify({'error': f'work order {wo_id!r} not found'}), 404)
    return wo, None


def _rule_error(exc: MaintenanceError) -> ResponseReturnValue:
    code = 409 if isinstance(exc, (InvalidTransitionError, NoTechnicianError)) else 422
    return jsonify({'error': str(exc)}), code


@work_orders_bp.route('', methods=['GET'])
def list_work_orders() -> ResponseReturnValue:
    stmt = select(WorkOrderModel)
    if status := request.args.get('status'):
        stmt = stmt.where(WorkOrderModel.status == status)
    if priority := request.args.get('priority'):
        stmt = stmt.where(WorkOrderModel.priority == priority)

    with _db() as db:
        rows = db.scalars(stmt.order_by(WorkOrderModel.due_by)).all()
        return jsonify([wo.to_dict() for wo in rows]), 200


@work_orders_bp.route('/<wo_id>/assign', methods=['POST'])
def assign_work_order(wo_id: str) -> ResponseReturnValue:
    body: Any = request.get_json(silent=True) or {}
    if not isinstance(body, dict):
        return jsonify({'error': 'request body must be a JSON object'}), 400

    with _db() as db:
        wo, err = _get_wo_or_404(db, wo_id)
        if err or wo is None:
            return err  # type: ignore[return-value]

        try:
            if (requested_id := body.get('tech_id')) is not None:
                tech = db.get(TechnicianModel, str(requested_id))
                if tech is None or tech.absent or wo.skill_required not in tech.skills:
                    return jsonify({'error': f'technician {requested_id!r} is not qualified or available'}), 409
                transition_status(wo, 'assigned')
                wo.technician_id = tech.tech_id
                tech_id = tech.tech_id
            else:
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
                chosen = assign_technician(wo, asset, techs, counts, current_shift=str(body.get('current_shift', 'A')))
                tech_id = chosen.tech_id
        except MaintenanceError as exc:
            return _rule_error(exc)

        db.commit()
        return jsonify({'technician_id': tech_id}), 200


@work_orders_bp.route('/<wo_id>/start', methods=['POST'])
def start_work_order(wo_id: str) -> ResponseReturnValue:
    body, err = _json_body('lock_out_confirmed')
    if err or body is None:
        return err  # type: ignore[return-value]

    with _db() as db:
        wo, wo_err = _get_wo_or_404(db, wo_id)
        if wo_err or wo is None:
            return wo_err  # type: ignore[return-value]
        try:
            start_work(wo, db.get(AssetModel, wo.asset_id), bool(body['lock_out_confirmed']), body.get('lock_number'))
        except MaintenanceError as exc:
            return _rule_error(exc)

        db.commit()
        return jsonify({'status': wo.status}), 200


@work_orders_bp.route('/<wo_id>/parts', methods=['POST'])
def add_work_order_part(wo_id: str) -> ResponseReturnValue:
    body, err = _json_body('part_no', 'qty', 'unit_cost')
    if err or body is None:
        return err  # type: ignore[return-value]

    qty, unit_cost = body['qty'], body['unit_cost']
    part_no = str(body['part_no']).strip()
    if not part_no:
        return jsonify({'error': 'part_no cannot be empty'}), 422
    if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1:
        return jsonify({'error': 'qty must be a whole integer of 1 or more'}), 422
    if isinstance(unit_cost, bool) or not isinstance(unit_cost, (int, float)) or unit_cost < 0:
        return jsonify({'error': 'unit_cost must be 0 or more'}), 422

    with _db() as db:
        wo, wo_err = _get_wo_or_404(db, wo_id)
        if wo_err or wo is None:
            return wo_err  # type: ignore[return-value]
        if wo.status not in {'in_progress', 'waiting_parts'}:
            return jsonify({'error': f'cannot issue parts while status is {wo.status!r}'}), 409

        part = PartIssueModel(wo_id=wo.wo_id, part_no=part_no, qty=qty, unit_cost=Decimal(str(unit_cost)))
        db.add(part)
        db.commit()
        return jsonify({'part_issue_id': part.id}), 201


@work_orders_bp.route('/<wo_id>/complete', methods=['POST'])
def complete_wo(wo_id: str) -> ResponseReturnValue:
    body, err = _json_body('action_taken')
    if err or body is None:
        return err  # type: ignore[return-value]

    with _db() as db:
        wo, wo_err = _get_wo_or_404(db, wo_id)
        if wo_err or wo is None:
            return wo_err  # type: ignore[return-value]
        try:
            complete_work_order(wo, str(body['action_taken']))
        except MaintenanceError as exc:
            return _rule_error(exc)

        db.commit()
        return jsonify({'status': wo.status}), 200


@work_orders_bp.route('/<wo_id>/close', methods=['POST'])
def close_wo(wo_id: str) -> ResponseReturnValue:
    body, err = _json_body('cause_code', 'downtime_min')
    if err or body is None:
        return err  # type: ignore[return-value]

    downtime_min = body['downtime_min']
    if isinstance(downtime_min, bool) or not isinstance(downtime_min, int):
        return jsonify({'error': 'downtime_min must be a whole integer'}), 422

    with _db() as db:
        wo, wo_err = _get_wo_or_404(db, wo_id)
        if wo_err or wo is None:
            return wo_err  # type: ignore[return-value]
        asset = db.get(AssetModel, wo.asset_id)
        if asset is None:
            return jsonify({'error': f'asset {wo.asset_id!r} not found'}), 404

        action_taken = wo.action_taken or '' if body.get('action_taken') is None else str(body['action_taken'])
        root_cause = body.get('root_cause_text')
        record = RepairRecordModel(
            wo_id=wo.wo_id,
            cause_code=str(body['cause_code']),
            action_taken=action_taken,
            downtime_min=downtime_min,
            root_cause_text=str(root_cause) if root_cause is not None else None,
            closed_by=str(body.get('closed_by') or wo.technician_id or 'technician'),
        )
        try:
            close_work_order(wo, asset, record)
        except MaintenanceError as exc:
            return _rule_error(exc)

        db.add(record)
        db.commit()
        return jsonify({'status': wo.status}), 200
