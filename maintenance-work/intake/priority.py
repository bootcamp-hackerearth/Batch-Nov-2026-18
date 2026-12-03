from datetime import datetime, timedelta

from config import (
    P1_RESPONSE_MIN,
    P2_RESPONSE_HOURS,
    P3_RESPONSE_HOURS,
    P4_RESPONSE_WORKDAYS,
)
from errors import InvalidTransitionError, ValidationError
from models import WorkOrder

VALID_PRIORITIES = {'P1', 'P2', 'P3', 'P4'}


def _add_working_days(start: datetime, workdays: int) -> datetime:
    """Add working days (Monday-Friday) to a timestamp."""
    current = start
    added = 0
    while added < workdays:
        current += timedelta(days=1)
        if current.weekday() < 5:  # 0=Mon .. 4=Fri
            added += 1
    return current


def calculate_priority(
    safety_impact: str,
    production_impact: str,
    asset_criticality: str,
) -> str:
    """Compute priority P1-P4 using TDD Section 15 priority matrix (F-02, R-01)."""
    if safety_impact == 'major' or production_impact == 'line_down':
        return 'P1'
    if safety_impact == 'minor' or production_impact == 'partial':
        return 'P2'
    if asset_criticality == 'A':
        return 'P2'
    if production_impact == 'none':
        return 'P3'
    return 'P4'


def calculate_due_by(created_at: datetime, priority: str) -> datetime:
    """Calculate the SLA due timestamp for a priority level (R-02)."""
    if priority == 'P1':
        return created_at + timedelta(minutes=P1_RESPONSE_MIN)
    if priority == 'P2':
        return created_at + timedelta(hours=P2_RESPONSE_HOURS)
    if priority == 'P3':
        return created_at + timedelta(hours=P3_RESPONSE_HOURS)
    if priority == 'P4':
        return _add_working_days(created_at, P4_RESPONSE_WORKDAYS)
    raise ValidationError(f'invalid priority: {priority}', rule_id='R-02')


def update_priority(work_order: WorkOrder, new_priority: str) -> WorkOrder:
    """Update work order priority unless the work order is already closed (R-01)."""
    if work_order.status == 'closed':
        raise InvalidTransitionError('cannot change priority after work order is closed', rule_id='R-01')
    if new_priority not in VALID_PRIORITIES:
        raise ValidationError(f'invalid priority: {new_priority}', rule_id='R-01')
    work_order.priority = new_priority
    return work_order
