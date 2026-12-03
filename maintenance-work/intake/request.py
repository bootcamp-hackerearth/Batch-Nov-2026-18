from datetime import datetime, timezone
import uuid

from errors import ValidationError
from intake.priority import calculate_due_by, calculate_priority
from models import Asset, BreakdownRequest, WorkOrder

VALID_SAFETY_IMPACTS = {'none', 'minor', 'major'}
VALID_PRODUCTION_IMPACTS = {'none', 'partial', 'line_down'}
MAX_SYMPTOM_LENGTH = 500


def create_breakdown_request(
    asset: Asset,
    reported_by: str,
    symptom: str,
    safety_impact: str,
    production_impact: str,
    skill_required: str = 'mechanical',
    created_at: datetime | None = None,
) -> tuple[BreakdownRequest, WorkOrder]:
    """Validate a breakdown report and create both request and initial work order (F-01, F-02)."""
    clean_reporter = reported_by.strip()
    clean_symptom = symptom.strip()

    if not clean_reporter:
        raise ValidationError('reported_by cannot be empty', rule_id='F-01')
    if not clean_symptom:
        raise ValidationError('symptom cannot be empty', rule_id='F-01')
    if len(clean_symptom) > MAX_SYMPTOM_LENGTH:
        raise ValidationError(f'symptom exceeds {MAX_SYMPTOM_LENGTH} characters', rule_id='F-01')
    if safety_impact not in VALID_SAFETY_IMPACTS:
        raise ValidationError(f'invalid safety_impact: {safety_impact}', rule_id='F-01')
    if production_impact not in VALID_PRODUCTION_IMPACTS:
        raise ValidationError(f'invalid production_impact: {production_impact}', rule_id='F-01')

    timestamp = created_at or datetime.now(timezone.utc)
    priority = calculate_priority(safety_impact, production_impact, asset.criticality)
    due_by = calculate_due_by(timestamp, priority)

    req_id = str(uuid.uuid4())
    wo_id = str(uuid.uuid4())

    request_obj = BreakdownRequest(
        request_id=req_id,
        asset_id=asset.asset_id,
        reported_by=clean_reporter,
        symptom=clean_symptom,
        safety_impact=safety_impact,
        production_impact=production_impact,
        priority=priority,
        created_at=timestamp,
    )
    work_order = WorkOrder(
        wo_id=wo_id,
        request_id=req_id,
        asset_id=asset.asset_id,
        status='new',
        priority=priority,
        skill_required=skill_required,
        created_at=timestamp,
        due_by=due_by,
    )
    return request_obj, work_order
