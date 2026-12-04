from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _loader import load_mod

calculate_priority = load_mod("intake/priority.py", "mw_intake_priority").calculate_priority
BreakdownRequest = load_mod("models.py", "mw_models").BreakdownRequest


def submit_breakdown_request(
    request_id: str,
    asset_id: str,
    reported_by: str,
    symptom: str,
    safety_impact: str = "none",
    production_impact: str = "none",
    created_at: datetime | None = None,
) -> BreakdownRequest:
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
