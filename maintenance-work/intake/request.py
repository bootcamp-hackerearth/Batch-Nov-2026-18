from datetime import datetime, timezone
from api.db import db
from api.models import Asset, BreakdownRequest, WorkOrder
from intake.priority import calculate_due_by, calculate_priority

SAFETY_IMPACTS = {"none", "minor", "major"}
PRODUCTION_IMPACTS = {"none", "partial", "line_down"}


def create_breakdown(data):
    asset_id = data.get("asset_id")
    reported_by = data.get("reported_by")
    symptom = data.get("symptom")
    safety_impact = data.get("safety_impact")
    production_impact = data.get("production_impact")

    if not asset_id or not reported_by or not isinstance(symptom, str) or not symptom.strip():
        return {"error": "asset_id, reported_by, and symptom are required"}, 422
    if len(symptom) > 500:
        return {"error": "symptom must be 500 characters or fewer"}, 422
    if safety_impact not in SAFETY_IMPACTS or production_impact not in PRODUCTION_IMPACTS:
        return {"error": "invalid impact value"}, 422

    asset = db.session.get(Asset, asset_id)
    if not asset:
        return {"error": "asset not found"}, 422

    created_at = datetime.now(timezone.utc).replace(tzinfo=None)
    priority = calculate_priority(safety_impact, production_impact, asset.criticality)
    due_by = calculate_due_by(created_at, priority)

    try:
        req = BreakdownRequest(
            asset_id=asset_id,
            reported_by=reported_by,
            symptom=symptom,
            safety_impact=safety_impact,
            production_impact=production_impact,
            priority=priority,
            created_at=created_at,
        )
        db.session.add(req)
        db.session.flush()

        default_skill = asset.energy_types[0] if asset.energy_types else "mechanical"
        wo = WorkOrder(
            request_id=req.request_id,
            asset_id=asset_id,
            status="new",
            skill_required=data.get("skill_required") or default_skill,
            due_by=due_by,
        )
        db.session.add(wo)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return {
        "request_id": req.request_id,
        "wo_id": wo.wo_id,
        "priority": priority,
        "due_by": due_by.isoformat(),
    }, 201
