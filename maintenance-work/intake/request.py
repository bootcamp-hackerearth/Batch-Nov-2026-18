from datetime import datetime, timezone

from intake.priority import calculate_priority
from models import BreakdownRequest

VALID_SAFETY_IMPACTS = {"none", "minor", "major"}
VALID_PRODUCTION_IMPACTS = {"none", "partial", "line_down"}


def create_breakdown_request(
    asset_id,
    reported_by,
    symptom,
    safety_impact,
    production_impact,
    criticality,
    request_id,
    created_at=None,
):
    if safety_impact not in VALID_SAFETY_IMPACTS:
        raise ValueError("safety_impact must be none, minor or major")
    if production_impact not in VALID_PRODUCTION_IMPACTS:
        raise ValueError("production_impact must be none, partial or line_down")

    created_at = created_at or datetime.now(timezone.utc)
    priority = calculate_priority(
        safety_impact,
        production_impact,
        criticality,
    )

    return BreakdownRequest(
        asset_id=asset_id,
        reported_by=reported_by,
        symptom=symptom,
        safety_impact=safety_impact,
        production_impact=production_impact,
        priority=priority,
        request_id=request_id,
        created_at=created_at,
    )
