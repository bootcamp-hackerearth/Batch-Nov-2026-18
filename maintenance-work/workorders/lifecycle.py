# workorders/lifecycle.py: Enforces valid WorkOrder status transitions via a state machine.
from errors import InvalidTransitionError, ValidationError

ALLOWED_TRANSITIONS = {
    'new': {'assigned'},
    'assigned': {'in_progress'},
    'in_progress': {'waiting_parts', 'completed'},
    'waiting_parts': {'in_progress'},
    'completed': {'closed'},
    'closed': set(),
}


def transition_status(work_order, next_status):
    """Move a work order to next_status only if TDD Section 16 allows it (F-03)."""
    allowed = ALLOWED_TRANSITIONS.get(work_order.status, set())
    if next_status not in allowed:
        raise InvalidTransitionError(
            f'cannot transition work order from {work_order.status} to {next_status}',
            rule_id='F-03',
        )
    work_order.status = next_status
    return work_order


def check_matching_asset(work_order, asset, rule_id):
    """Verify work_order.asset_id matches asset.asset_id."""
    if work_order is not None and asset is not None:
        if work_order.asset_id != asset.asset_id:
            raise ValidationError(
                f'work order asset {work_order.asset_id} does not match {asset.asset_id}',
                rule_id=rule_id,
            )


def check_status(work_order, allowed_statuses, action_name, rule_id):
    """Verify work_order.status is allowed before running an action."""
    if work_order is not None and work_order.status not in allowed_statuses:
        raise InvalidTransitionError(
            f'cannot run {action_name} when work order is {work_order.status}',
            rule_id=rule_id,
        )
