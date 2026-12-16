from datetime import datetime, timezone
from api.db import db
from api.models import Asset, BreakdownRequest, RepairRecord, WorkOrder
from workorders.lifecycle import can_transition

_pending_actions = {}


def complete_work_order(wo_id, data):
    wo = db.session.get(WorkOrder, wo_id)
    if not wo:
        return {"error": "work order not found"}, 404
    if not can_transition(wo.status, "completed"):
        return {"error": "work order is not in_progress"}, 409

    action_taken = data.get("action_taken")
    if not isinstance(action_taken, str) or not action_taken.strip():
        return {"error": "action_taken is required"}, 422

    try:
        wo.status = "completed"
        wo.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.session.commit()
        _pending_actions[wo_id] = action_taken.strip()
    except Exception:
        db.session.rollback()
        raise
    return {"status": wo.status}, 200


def close_work_order(wo_id, data):
    wo = db.session.get(WorkOrder, wo_id)
    if not wo:
        return {"error": "work order not found"}, 404
    if not can_transition(wo.status, "closed"):
        return {"error": f"cannot close work order in status {wo.status}"}, 409

    cause_code = data.get("cause_code")
    downtime_min = data.get("downtime_min")
    root_cause_text = data.get("root_cause_text")
    action_taken = data.get("action_taken") or _pending_actions.get(wo_id)

    if not cause_code or downtime_min is None or not action_taken:
        return {"error": "repair record required"}, 422
    if not isinstance(downtime_min, int) or isinstance(downtime_min, bool) or downtime_min < 0:
        return {"error": "downtime_min must be an integer 0 or more"}, 422

    asset = db.session.get(Asset, wo.asset_id)
    if not asset or cause_code not in (asset.cause_codes or []):
        return {"error": "cause code not in asset list"}, 422

    req = db.session.get(BreakdownRequest, wo.request_id)
    if req and req.priority in {"P1", "P2"} and (
        not isinstance(root_cause_text, str) or not root_cause_text.strip()
    ):
        return {"error": "root cause required for P1 and P2"}, 422

    try:
        record = RepairRecord(
            wo_id=wo_id,
            cause_code=cause_code,
            action_taken=action_taken.strip(),
            downtime_min=downtime_min,
            root_cause_text=root_cause_text.strip() if isinstance(root_cause_text, str) and root_cause_text.strip() else None,
            closed_by=data.get("closed_by") or wo.technician_id or "system",
        )
        db.session.add(record)
        wo.status = "closed"
        wo.closed_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.session.commit()
        _pending_actions.pop(wo_id, None)
    except Exception:
        db.session.rollback()
        raise
    return {"status": wo.status}, 200
