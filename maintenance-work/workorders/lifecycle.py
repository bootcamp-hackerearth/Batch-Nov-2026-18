from datetime import datetime, timezone
from functools import wraps
import inspect

from errors import InvalidTransitionError, ValidationError

ALLOWED_TRANSITIONS = {
    "new": {"assigned"},
    "assigned": {"in_progress"},
    "in_progress": {"waiting_parts", "completed"},
    "waiting_parts": {"in_progress"},
    "completed": {"closed"},
    "closed": set(),
}


def _bind_call_args(func, args, kwargs):
    """Bind positional and keyword arguments against func's signature."""
    sig = inspect.signature(func)
    return sig.bind_partial(*args, **kwargs).arguments


def transition_status(work_order, next_status):
    """Move a work order to next_status only if TDD Section 16 allows it (F-03)."""
    valid_targets = ALLOWED_TRANSITIONS.get(work_order.status, set())
    if next_status not in valid_targets:
        raise InvalidTransitionError(
            f"cannot transition work order from {work_order.status} to {next_status}",
            rule_id="F-03",
        )
    work_order.status = next_status
    if next_status == "in_progress" and work_order.started_at is None:
        work_order.started_at = datetime.now(timezone.utc)
    return work_order


transition_work_order = transition_status


def require_matching_asset(rule_id):
    """Decorator that verifies work_order.asset_id matches asset.asset_id."""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            bound = _bind_call_args(func, args, kwargs)
            wo = bound.get("work_order")
            asset = bound.get("asset")
            if wo is not None and asset is not None:
                if wo.asset_id != asset.asset_id:
                    raise ValidationError(
                        f"work order asset {wo.asset_id} does not match {asset.asset_id}",
                        rule_id=rule_id,
                    )
            return func(*args, **kwargs)

        return wrapper

    return decorator


def require_status(allowed_statuses, rule_id):
    """Decorator that checks work_order.status before running an action."""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            bound = _bind_call_args(func, args, kwargs)
            wo = bound.get("work_order")
            if wo is not None and wo.status not in allowed_statuses:
                raise InvalidTransitionError(
                    f"cannot run {func.__name__} when work order is {wo.status}",
                    rule_id=rule_id,
                )
            return func(*args, **kwargs)

        return wrapper

    return decorator