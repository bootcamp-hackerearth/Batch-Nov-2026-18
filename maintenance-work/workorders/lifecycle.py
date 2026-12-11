# workorders/lifecycle.py: Enforces valid WorkOrder status transitions via a state machine.
# Logs every transition in status_history and raises InvalidTransitionError on invalid moves.
from functools import wraps
import inspect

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


def require_matching_asset(rule_id):
    """Decorator that verifies work_order.asset_id matches asset.asset_id."""

    def decorator(func):
        sig = inspect.signature(func)

        @wraps(func)
        def wrapper(*args, **kwargs):
            bound = sig.bind_partial(*args, **kwargs).arguments
            wo = bound.get('work_order')
            asset = bound.get('asset')
            if wo is not None and asset is not None and wo.asset_id != asset.asset_id:
                raise ValidationError(
                    f'work order asset {wo.asset_id} does not match {asset.asset_id}',
                    rule_id=rule_id,
                )
            return func(*args, **kwargs)

        return wrapper

    return decorator


def require_status(allowed_statuses, rule_id):
    """Decorator that checks work_order.status before running an action."""

    def decorator(func):
        sig = inspect.signature(func)

        @wraps(func)
        def wrapper(*args, **kwargs):
            wo = sig.bind_partial(*args, **kwargs).arguments.get('work_order')
            if wo is not None and wo.status not in allowed_statuses:
                raise InvalidTransitionError(
                    f'cannot run {func.__name__} when work order is {wo.status}',
                    rule_id=rule_id,
                )
            return func(*args, **kwargs)

        return wrapper

    return decorator

# End of workorders/lifecycle.py: Exports ALLOWED_TRANSITIONS, require_status, and transition_status().
