from datetime import datetime, timezone
from api.db import db
from api.models import WorkOrder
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

    _pending_actions[wo_id] = action_taken.strip()
    wo.status = "completed"
    wo.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.session.commit()
    return {"status": wo.status}, 200
