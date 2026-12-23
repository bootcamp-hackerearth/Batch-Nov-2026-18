from datetime import datetime, timezone
from flask import current_app
from api.db import db
from api.models import Asset, BreakdownRequest, Technician, WorkOrder
from workorders.lifecycle import can_transition

CLOSED_STATUSES = {"completed", "closed"}


def get_current_shift(now=None):
    configured = current_app.config.get("CURRENT_SHIFT")
    if configured:
        return configured
    hour = (now or datetime.now(timezone.utc)).hour
    if 6 <= hour < 14:
        return "A"
    if 14 <= hour < 22:
        return "B"
    return "C"


def _open_work_order_count(tech_id):
    return (
        WorkOrder.query.filter(
            WorkOrder.technician_id == tech_id,
            WorkOrder.status.notin_(CLOSED_STATUSES),
        ).count()
    )


def assign_work_order(wo_id, data):
    wo = db.session.get(WorkOrder, wo_id)
    if not wo:
        return {"error": "work order not found"}, 404
    if not can_transition(wo.status, "assigned"):
        return {"error": f"cannot assign work order in status {wo.status}"}, 409

    shift = data.get("shift") or get_current_shift()
    req = db.session.get(BreakdownRequest, wo.request_id)

    tech_id = data.get("tech_id")
    if tech_id:
        tech = db.session.get(Technician, tech_id)
        on_shift = tech and tech.shift == shift
        p1_on_call = tech and req and req.priority == "P1" and tech.on_call
        if not tech or wo.skill_required not in (tech.skills or []) or (not on_shift and not p1_on_call):
            return {"error": "no qualified technician available"}, 409
    else:
        asset = db.session.get(Asset, wo.asset_id)

        all_techs = Technician.query.all()
        candidates = [
            t for t in all_techs
            if wo.skill_required in (t.skills or []) and t.shift == shift
        ]
        if not candidates and req and req.priority == "P1":
            candidates = [
                t for t in all_techs
                if wo.skill_required in (t.skills or []) and t.on_call
            ]
        if not candidates:
            return {"error": "no qualified technician available"}, 409

        candidates.sort(
            key=lambda t: (0 if asset and t.zone == asset.zone else 1, _open_work_order_count(t.tech_id), t.tech_id)
        )
        tech = candidates[0]

    try:
        wo.technician_id = tech.tech_id
        wo.status = "assigned"
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return {"technician_id": tech.tech_id}, 200
