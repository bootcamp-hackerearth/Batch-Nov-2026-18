"""S2-T12, S2-T15: Work Order list, assign, and start routes."""

from typing import Any

from flask import Blueprint, current_app, jsonify, request
from flask.typing import ResponseReturnValue
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db_models import AssetModel, TechnicianModel, WorkOrderModel
from errors import InvalidTransitionError, LockoutRequiredError, NoTechnicianError
from workorders.dispatch import assign_technician
from workorders.lifecycle import transition_status
from workorders.lockout import start_work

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
