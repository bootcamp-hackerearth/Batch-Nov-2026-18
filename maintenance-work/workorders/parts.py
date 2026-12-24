from decimal import Decimal, InvalidOperation
from sqlalchemy import func
from api.db import db
from api.models import PartIssue, WorkOrder

PART_ISSUE_ALLOWED_STATUSES = {"in_progress", "waiting_parts"}

SPARE_STOCK = {
    "BRG-100": 20,
    "SEAL-200": 15,
    "BELT-300": 20,
    "VALVE-400": 12,
    "SENSOR-500": 15,
}


def get_remaining_stock(part_no):
    if part_no not in SPARE_STOCK:
        return None
    used = (
        db.session.query(func.coalesce(func.sum(PartIssue.qty), 0))
        .filter(PartIssue.part_no == part_no)
        .scalar()
    )
    return SPARE_STOCK[part_no] - int(used)


def get_work_order_parts_cost(wo_id):
    issues = PartIssue.query.filter_by(wo_id=wo_id).all()
    return sum((Decimal(i.qty) * Decimal(i.unit_cost) for i in issues), Decimal("0.00"))


def issue_part(wo_id, data):
    wo = db.session.get(WorkOrder, wo_id)
    if not wo:
        return {"error": "work order not found"}, 404
    if wo.status not in PART_ISSUE_ALLOWED_STATUSES:
        return {"error": f"cannot issue parts for work order in status {wo.status}"}, 409

    part_no = data.get("part_no")
    qty = data.get("qty")
    unit_cost = data.get("unit_cost")

    if not isinstance(qty, int) or isinstance(qty, bool) or qty < 1:
        return {"error": "qty must be at least 1"}, 422
    if not part_no or unit_cost is None:
        return {"error": "part_no and unit_cost are required"}, 422
    try:
        cost = Decimal(str(unit_cost))
    except InvalidOperation:
        return {"error": "invalid unit_cost"}, 422
    if cost < 0:
        return {"error": "unit_cost must be 0 or more"}, 422

    remaining = get_remaining_stock(part_no)
    if remaining is None:
        return {"error": "unknown part_no"}, 422
    if remaining < qty:
        return {"error": "insufficient spare stock"}, 422

    try:
        issue = PartIssue(wo_id=wo_id, part_no=part_no, qty=qty, unit_cost=cost)
        db.session.add(issue)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return {
        "part_issue_id": issue.id,
        "total_cost": float(get_work_order_parts_cost(wo_id)),
        "remaining_stock": remaining - qty,
    }, 201
