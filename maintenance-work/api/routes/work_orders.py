"""Work order routes: list, assign, start (LOTO), parts, complete, and close."""

from decimal import Decimal

from flask import Blueprint, current_app, jsonify, request
from sqlalchemy import func, select

from db_models import (
    AssetModel,
    PartIssueModel,
    RepairRecordModel,
    SpareStockModel,
    TechnicianModel,
    WorkOrderModel,
)
from errors import InvalidTransitionError, MaintenanceError, NoTechnicianError
from workorders.dispatch import assign_technician
from workorders.lifecycle import transition_status
from workorders.lockout import start_work
from workorders.repair import close_work_order, complete_work_order

work_orders_bp = Blueprint('work_orders', __name__)


def _db():
    return current_app.extensions['session_factory']()


def _json_body(*required):
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return None, (jsonify({'error': 'request body must be a JSON object'}), 400)

    for key in required:
        if key not in body:
            msg = f"{', '.join(required)} required"
            return None, (jsonify({'error': msg}), 400)
    return body, None


def _get_wo_or_404(db, wo_id):
    wo = db.get(WorkOrderModel, wo_id)
    if wo is None:
        return None, (jsonify({'error': f'work order {wo_id!r} not found'}), 404)
    return wo, None


def _require_str(value, field):
    if not isinstance(value, str):
        return jsonify({'error': f'{field} must be a string'}), 422
    return None


def _rule_error(exc):
    if isinstance(exc, (InvalidTransitionError, NoTechnicianError)):
        code = 409
    else:
        code = 422
    return jsonify({'error': str(exc)}), code


@work_orders_bp.route('', methods=['GET'])
def list_work_orders():
    stmt = select(WorkOrderModel)
    status = request.args.get('status')
    if status:
        stmt = stmt.where(WorkOrderModel.status == status)

    priority = request.args.get('priority')
    if priority:
        stmt = stmt.where(WorkOrderModel.priority == priority)

    with _db() as db:
        rows = db.scalars(stmt.order_by(WorkOrderModel.due_by)).all()
        items = []
        for wo in rows:
            items.append(wo.to_dict())
        return jsonify(items), 200


@work_orders_bp.route('/<wo_id>/assign', methods=['POST'])
def assign_work_order(wo_id):
    body = request.get_json(silent=True)
    if body is None:
        body = {}
    if not isinstance(body, dict):
        return jsonify({'error': 'request body must be a JSON object'}), 400

    with _db() as db:
        wo, err = _get_wo_or_404(db, wo_id)
        if err is not None:
            return err

        try:
            requested_id = body.get('tech_id')
            if requested_id is not None:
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
                shift = str(body.get('current_shift', 'A'))
                chosen = assign_technician(wo, asset, techs, counts, current_shift=shift)
                tech_id = chosen.tech_id
        except MaintenanceError as exc:
            return _rule_error(exc)

        db.commit()
        return jsonify({'technician_id': tech_id}), 200


@work_orders_bp.route('/<wo_id>/start', methods=['POST'])
def start_work_order(wo_id):
    body, err = _json_body('lock_out_confirmed')
    if err is not None:
        return err

    if not isinstance(body['lock_out_confirmed'], bool):
        return jsonify({'error': 'lock_out_confirmed must be a boolean'}), 422

    lock_number = body.get('lock_number')
    if lock_number is not None and not isinstance(lock_number, str):
        return jsonify({'error': 'lock_number must be a string'}), 422

    with _db() as db:
        wo, wo_err = _get_wo_or_404(db, wo_id)
        if wo_err is not None:
            return wo_err
        try:
            asset = db.get(AssetModel, wo.asset_id)
            start_work(wo, asset, body['lock_out_confirmed'], lock_number)
        except MaintenanceError as exc:
            return _rule_error(exc)

        db.commit()
        return jsonify({'status': wo.status}), 200


@work_orders_bp.route('/<wo_id>/parts', methods=['POST'])
def add_work_order_part(wo_id):
    body, err = _json_body('part_no', 'qty')
    if err is not None:
        return err

    str_err = _require_str(body['part_no'], 'part_no')
    if str_err is not None:
        return str_err

    qty = body['qty']
    unit_cost = body.get('unit_cost')
    part_no = body['part_no'].strip()
    if not part_no:
        return jsonify({'error': 'part_no cannot be empty'}), 422
    if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1:
        return jsonify({'error': 'qty must be a whole integer of 1 or more'}), 422
    if unit_cost is not None:
        if isinstance(unit_cost, bool) or not isinstance(unit_cost, (int, float)) or unit_cost < 0:
            return jsonify({'error': 'unit_cost must be 0 or more'}), 422

    with _db() as db:
        wo, wo_err = _get_wo_or_404(db, wo_id)
        if wo_err is not None:
            return wo_err
        if wo.status not in {'in_progress', 'waiting_parts'}:
            return jsonify({'error': f'cannot issue parts while status is {wo.status!r}'}), 409

        stock = db.get(SpareStockModel, part_no)
        if stock is None:
            return jsonify({'error': f'part {part_no!r} not found in spare stock'}), 422
        if stock.stock_qty < qty:
            return jsonify({'error': f'insufficient spare stock for {part_no}: requested {qty}, available {stock.stock_qty}'}), 422

        if unit_cost is None:
            resolved_cost = stock.unit_cost
        else:
            resolved_cost = Decimal(str(unit_cost)).quantize(Decimal('0.01'))
            if resolved_cost != stock.unit_cost:
                return jsonify({'error': f'unit_cost for {part_no} must match spare stock price {stock.unit_cost}'}), 422

        stock.stock_qty = stock.stock_qty - qty
        part = PartIssueModel(wo_id=wo.wo_id, part_no=part_no, qty=qty, unit_cost=resolved_cost)
        db.add(part)
        db.commit()
        return jsonify({'part_issue_id': part.id}), 201


@work_orders_bp.route('/<wo_id>/complete', methods=['POST'])
def complete_wo(wo_id):
    body, err = _json_body('action_taken')
    if err is not None:
        return err

    str_err = _require_str(body['action_taken'], 'action_taken')
    if str_err is not None:
        return str_err

    with _db() as db:
        wo, wo_err = _get_wo_or_404(db, wo_id)
        if wo_err is not None:
            return wo_err
        try:
            complete_work_order(wo, body['action_taken'])
        except MaintenanceError as exc:
            return _rule_error(exc)

        db.commit()
        return jsonify({'status': wo.status}), 200


@work_orders_bp.route('/<wo_id>/close', methods=['POST'])
def close_wo(wo_id):
    body, err = _json_body('cause_code', 'downtime_min')
    if err is not None:
        return err

    str_err = _require_str(body['cause_code'], 'cause_code')
    if str_err is not None:
        return str_err

    downtime_min = body['downtime_min']
    if isinstance(downtime_min, bool) or not isinstance(downtime_min, int):
        return jsonify({'error': 'downtime_min must be a whole integer'}), 422

    for optional_field in ('action_taken', 'root_cause_text', 'closed_by'):
        if body.get(optional_field) is not None and not isinstance(body[optional_field], str):
            return jsonify({'error': f'{optional_field} must be a string'}), 422

    with _db() as db:
        wo, wo_err = _get_wo_or_404(db, wo_id)
        if wo_err is not None:
            return wo_err
        asset = db.get(AssetModel, wo.asset_id)
        if asset is None:
            return jsonify({'error': f'asset {wo.asset_id!r} not found'}), 404

        if body.get('action_taken') is None:
            action_taken = wo.action_taken or ''
        else:
            action_taken = body['action_taken']

        root_cause_value = body.get('root_cause_text')
        closed_by = body.get('closed_by') or wo.technician_id or 'technician'
        record = RepairRecordModel(
            wo_id=wo.wo_id,
            cause_code=body['cause_code'],
            action_taken=action_taken,
            downtime_min=downtime_min,
            root_cause_text=root_cause_value,
            closed_by=closed_by,
        )
        try:
            close_work_order(wo, asset, record)
        except MaintenanceError as exc:
            return _rule_error(exc)

        db.add(record)
        db.commit()
        return jsonify({'status': wo.status}), 200
