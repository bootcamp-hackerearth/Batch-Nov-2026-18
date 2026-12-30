import uuid
from datetime import datetime, timedelta, timezone



from models import Asset, BreakdownRequest, WorkOrder
from .priority import calculate_priority


RESPONSE_TARGETS = {
    "P1": timedelta(minutes=30),
    "P2": timedelta(hours=2),
    "P3": timedelta(hours=8),
    "P4": timedelta(days=3),
}

def add_working_days(start_date, days):
    while days > 0:
        start_date += timedelta(days=1)

        if start_date.weekday() < 5:
            days -= 1

    return start_date

def create_breakdown_request(
    db,
    asset_id: str,
    reported_by: str,
    symptom: str,
    safety_impact: str,
    production_impact: str
):
    asset = db.get(Asset, asset_id)

    if asset is None:
        raise ValueError("Asset not found")

    energy_types = asset.energy_types

    if not energy_types:
       raise ValueError("Asset has no energy types configured")

    priority = calculate_priority(
        safety_impact,
        production_impact,
        asset.criticality
    )

    created_at = datetime.now(timezone.utc)

    if priority == "P4":
        due_by = add_working_days(created_at, 3)
    else:
        due_by = created_at + RESPONSE_TARGETS[priority]

    request = BreakdownRequest(
        request_id=str(uuid.uuid4()),
        asset_id=asset_id,
        reported_by=reported_by,
        symptom=symptom,
        safety_impact=safety_impact,
        production_impact=production_impact,
        priority=priority,
        created_at=created_at
    )


    work_order = WorkOrder(
        wo_id=str(uuid.uuid4()),
        request_id=request.request_id,
        asset_id=asset_id,
        status="new",
        skill_required=energy_types[0],
        due_by=due_by
    )

    try:
        db.add(request)
        db.add(work_order)
        db.commit()
        db.refresh(request)
        db.refresh(work_order)
    except Exception:
        db.rollback()
        raise

    return {
        "request_id": request.request_id,
        "wo_id": work_order.wo_id,
        "priority": priority,
        "due_by": due_by
    }