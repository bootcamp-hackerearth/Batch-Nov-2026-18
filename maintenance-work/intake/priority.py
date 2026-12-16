# intake/priority.py: Calculates initial P1-P4 priority and SLA deadlines from asset criticality and impacts.
# Also handles priority updates with closed-status guard (R-01).
from datetime import timedelta

from config import (
    P1_RESPONSE_MIN,
    P2_RESPONSE_HOURS,
    P3_RESPONSE_HOURS,
    P4_RESPONSE_WORKDAYS,
)
from errors import InvalidTransitionError, ValidationError

# Set of allowed priority codes (unique values for fast 'in' validation checks)
VALID_PRIORITIES = {'P1', 'P2', 'P3', 'P4'}


def _add_working_days(start, workdays):
    """Add working days (Monday-Friday) to a timestamp."""
    current = start
    added = 0
    while added < workdays:
        current = current + timedelta(days=1)
        if current.weekday() < 5:  # 0=Mon .. 4=Fri
            added = added + 1
    return current


def calculate_priority(safety_impact, production_impact, asset_criticality):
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


def calculate_due_by(created_at, priority):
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


def update_priority(work_order, new_priority, role='supervisor'):
    """Update priority and SLA due_by only for supervisors on open orders (R-01, R-02)."""
    if work_order.status == 'closed':
        raise InvalidTransitionError('cannot change priority after work order is closed', rule_id='R-01')
    if role.strip().lower() != 'supervisor':
        raise InvalidTransitionError('only a supervisor can change work order priority', rule_id='R-01')
    if new_priority not in VALID_PRIORITIES:
        raise ValidationError(f'invalid priority: {new_priority}', rule_id='R-01')
    work_order.priority = new_priority
    if work_order.created_at is not None:
        work_order.due_by = calculate_due_by(work_order.created_at, new_priority)
    return work_order

# End of intake/priority.py: Returns (priority, sla_deadline) or updated WorkOrder.
