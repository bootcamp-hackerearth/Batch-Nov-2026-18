from flask import Blueprint, jsonify, request
from api.db import db
from api.models import BreakdownRequest, WorkOrder
from intake.request import create_breakdown
from workorders.dispatch import assign_work_order
from workorders.lockout import start_work_order
from workorders.parts import issue_part
from workorders.repair import close_work_order, complete_work_order
from reports.mttr import get_mttr
from reports.repeats import get_repeats

breakdowns_bp = Blueprint("breakdowns", __name__, url_prefix="/api/v1/breakdowns")
work_orders_bp = Blueprint("work_orders", __name__, url_prefix="/api/v1/work-orders")
reports_bp = Blueprint("reports", __name__, url_prefix="/api/v1/reports")


def _serialize_work_order(wo, priority):
    return {
        "wo_id": wo.wo_id,
        "request_id": wo.request_id,
        "asset_id": wo.asset_id,
        "priority": priority,
        "status": wo.status,
        "skill_required": wo.skill_required,
        "technician_id": wo.technician_id,
        "lock_out_confirmed": wo.lock_out_confirmed,
        "lock_number": wo.lock_number,
        "due_by": wo.due_by.isoformat() if wo.due_by else None,
        "started_at": wo.started_at.isoformat() if wo.started_at else None,
        "completed_at": wo.completed_at.isoformat() if wo.completed_at else None,
        "closed_at": wo.closed_at.isoformat() if wo.closed_at else None,
    }


@breakdowns_bp.route("", methods=["POST"])
def post_breakdown():
    body, status = create_breakdown(request.get_json(silent=True) or {})
    return jsonify(body), status


@work_orders_bp.route("", methods=["GET"])
def list_work_orders():
    status = request.args.get("status")
    priority = request.args.get("priority")

    query = db.session.query(WorkOrder, BreakdownRequest.priority).join(
        BreakdownRequest, WorkOrder.request_id == BreakdownRequest.request_id
    )
    if status:
        query = query.filter(WorkOrder.status == status)
    if priority:
        query = query.filter(BreakdownRequest.priority == priority)

    return jsonify([_serialize_work_order(wo, prio) for wo, prio in query.all()]), 200


@work_orders_bp.route("/<wo_id>/assign", methods=["POST"])
def post_assign(wo_id):
    body, status = assign_work_order(wo_id, request.get_json(silent=True) or {})
    return jsonify(body), status


@work_orders_bp.route("/<wo_id>/start", methods=["POST"])
def post_start(wo_id):
    body, status = start_work_order(wo_id, request.get_json(silent=True) or {})
    return jsonify(body), status


@work_orders_bp.route("/<wo_id>/parts", methods=["POST"])
def post_parts(wo_id):
    body, status = issue_part(wo_id, request.get_json(silent=True) or {})
    return jsonify(body), status


@work_orders_bp.route("/<wo_id>/complete", methods=["POST"])
def post_complete(wo_id):
    body, status = complete_work_order(wo_id, request.get_json(silent=True) or {})
    return jsonify(body), status


@work_orders_bp.route("/<wo_id>/close", methods=["POST"])
def post_close(wo_id):
    body, status = close_work_order(wo_id, request.get_json(silent=True) or {})
    return jsonify(body), status


@reports_bp.route("/mttr", methods=["GET"])
def get_mttr_report():
    result = get_mttr(
        asset_class=request.args.get("asset_class") or None,
        date_from=request.args.get("from") or None,
        date_to=request.args.get("to") or None,
    )
    return jsonify(result), 200


@reports_bp.route("/repeats", methods=["GET"])
def get_repeats_report():
    days = request.args.get("days", type=int)
    return jsonify(get_repeats(days=days)), 200
