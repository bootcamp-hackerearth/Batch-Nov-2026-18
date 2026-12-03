from __future__ import annotations

from datetime import datetime, timezone

from mfg_cp06.models.asset_request import BreakdownRequest

VALID_SAFETY_IMPACTS = {"none", "minor", "major"}
VALID_PRODUCTION_IMPACTS = {"none", "partial", "line_down"}


def calculate_priority(safety_impact: str, production_impact: str) -> str:
    """Compute priority (P1-P4) from safety and production impact (F-02, R-01)."""
    safety = safety_impact.strip().lower()
    production = production_impact.strip().lower()

    if safety not in VALID_SAFETY_IMPACTS:
        raise ValueError(f"Invalid safety_impact: {safety_impact}")
    if production not in VALID_PRODUCTION_IMPACTS:
        raise ValueError(f"Invalid production_impact: {production_impact}")

    if safety == "major" or production == "line_down":
        return "P1"
    if safety == "minor" or production == "partial":
        return "P2"
    if safety == "none" and production == "none":
        return "P4"
    return "P3"


def create_breakdown_request(
    request_id: str,
    asset_id: str,
    reported_by: str,
    symptom: str,
    safety_impact: str = "none",
    production_impact: str = "none",
    created_at: datetime | None = None,
) -> BreakdownRequest:
    """Validate inputs and construct a BreakdownRequest with calculated priority (F-01, F-02)."""
    cleaned_symptom = symptom.strip()
    if not cleaned_symptom:
        raise ValueError("symptom cannot be empty")
    if len(cleaned_symptom) > 500:
        raise ValueError("symptom cannot exceed 500 characters")

    safety = safety_impact.strip().lower()
    production = production_impact.strip().lower()
    priority = calculate_priority(safety, production)

    return BreakdownRequest(
        request_id=request_id.strip(),
        asset_id=asset_id.strip(),
        reported_by=reported_by.strip(),
        symptom=cleaned_symptom,
        safety_impact=safety,
        production_impact=production,
        priority=priority,
        created_at=created_at or datetime.now(timezone.utc),
    )