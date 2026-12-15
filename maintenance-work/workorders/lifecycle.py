
from datetime import datetime, timezone

from models import Asset, WorkOrder


def start_work(
    db,
    wo_id: str,
    lock_out_confirmed: bool,
    lock_number: str | None
):
    work_order = db.get(WorkOrder, wo_id)

    if work_order is None:
        raise ValueError("Work order not found")

    if work_order.status != "assigned":
        raise ValueError("Work order must be assigned before starting")

    asset = db.get(Asset, work_order.asset_id)

    # Energy assets require lock-out confirmation.
    if asset.energy_types:
        if not lock_out_confirmed or not lock_number:
            raise ValueError("Lock-out confirmation and lock number are required")

    work_order.lock_out_confirmed = lock_out_confirmed
    work_order.lock_number = lock_number
    work_order.status = "in_progress"
    work_order.started_at = datetime.now(timezone.utc)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {
        "wo_id": work_order.wo_id,
        "status": work_order.status
    }
