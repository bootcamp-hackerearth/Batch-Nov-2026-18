from datetime import datetime, timezone
from api.db import db
from api.models import Asset, WorkOrder
from workorders.lifecycle import can_transition

ENERGY_TYPES_REQUIRING_LOCKOUT = {"electrical", "mechanical", "hydraulic"}


def requires_lockout(asset):
    return bool(set(asset.energy_types or []) & ENERGY_TYPES_REQUIRING_LOCKOUT)


def start_work_order(wo_id, data):
    wo = db.session.get(WorkOrder, wo_id)
    if not wo:
        return {"error": "work order not found"}, 404
    if not can_transition(wo.status, "in_progress"):
        return {"error": f"cannot start work order in status {wo.status}"}, 409

    asset = db.session.get(Asset, wo.asset_id)
    lock_out_confirmed = data.get("lock_out_confirmed") is True
    lock_number = data.get("lock_number")

    if asset and requires_lockout(asset) and (not lock_out_confirmed or not lock_number):
        return {"error": "lock-out required for energy assets"}, 422

    try:
        wo.lock_out_confirmed = lock_out_confirmed
        wo.lock_number = lock_number
        wo.status = "in_progress"
        wo.started_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return {"status": wo.status}, 200
