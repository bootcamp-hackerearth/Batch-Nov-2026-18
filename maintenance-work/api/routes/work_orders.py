"""S2-T12: Work Order list route."""

from flask import Blueprint, current_app, jsonify, request
from flask.typing import ResponseReturnValue
from sqlalchemy import select

from db_models import WorkOrderModel

work_orders_bp = Blueprint('work_orders', __name__)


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
