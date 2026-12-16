
from datetime import datetime, timezone

from models import WorkOrder
from models import Asset, BreakdownRequest, RepairRecord

def complete_work(db, wo_id: str, action_taken: str):
    work_order = db.get(WorkOrder, wo_id)

    if work_order is None:
        raise LookupError("Work order not found")

    if work_order.status != "in_progress":
        raise ValueError("Work order is not in progress")

    if not action_taken or not action_taken.strip():
        raise ValueError("Action taken is required")

    try:
        work_order.status = "completed"
        work_order.action_taken = action_taken.strip()
        work_order.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(work_order)

    except Exception:
        db.rollback()
        raise

    return {"status": "completed"}
def close_work(
    db,
    wo_id: str,
    cause_code: str,
    downtime_min: int,
    root_cause_text: str = None
):
    work_order = db.get(WorkOrder, wo_id)

    if work_order is None:
        raise LookupError("Work order not found")

    if work_order.status != "completed":
        raise ValueError("Work order must be completed before closing")

    asset = db.get(Asset, work_order.asset_id)
    breakdown = db.get(BreakdownRequest, work_order.request_id)

    if asset is None or breakdown is None:
        raise LookupError("Asset or breakdown request not found")

    if cause_code not in asset.cause_codes:
        raise ValueError("Invalid cause code")

    if breakdown.priority in ("P1", "P2"):
        if not root_cause_text or not root_cause_text.strip():
            raise ValueError("Root cause is required for P1 and P2")

    if not work_order.action_taken:
        raise ValueError("Action taken is missing")

    if not work_order.technician_id:
        raise ValueError("Technician is required to close work order")

    if downtime_min < 0:
        raise ValueError("Downtime cannot be negative")

    try:
        repair_record = RepairRecord(
            wo_id=wo_id,
            cause_code=cause_code,
            action_taken=work_order.action_taken,
            downtime_min=downtime_min,
            root_cause_text=root_cause_text,
            closed_by=work_order.technician_id
        )

        db.add(repair_record)

        work_order.status = "closed"
        work_order.closed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(work_order)

    except Exception:
        db.rollback()
        raise

    return {"status": "closed"}
