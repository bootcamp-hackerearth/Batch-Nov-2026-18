from errors import InvalidTransitionError
from models import WorkOrder

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    'new': {'assigned'},
    'assigned': {'in_progress'},
    'in_progress': {'waiting_parts', 'completed'},
    'waiting_parts': {'in_progress'},
    'completed': {'closed'},
    'closed': set(),
}


def transition_status(work_order: WorkOrder, next_status: str) -> WorkOrder:
    """Move a work order to next_status only if TDD Section 16 allows it (F-03)."""
    allowed = ALLOWED_TRANSITIONS.get(work_order.status, set())
    if next_status not in allowed:
        raise InvalidTransitionError(
            f'cannot transition work order from {work_order.status} to {next_status}',
            rule_id='F-03',
        )
    work_order.status = next_status
    return work_order
