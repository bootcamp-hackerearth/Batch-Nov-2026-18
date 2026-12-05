from datetime import timedelta

from config import (
    P1_RESPONSE_MIN,
    P2_RESPONSE_HOURS,
    P3_RESPONSE_HOURS,
    P4_RESPONSE_WORKDAYS,
)
from errors import InvalidTransitionError, ValidationError

VALID_PRIORITIES = {"P1", "P2", "P3", "P4"}
VALID_SAFETY = {"none", "minor", "major"}
VALID_CRITICALITY = {"A", "B", "C", "HIGH", "MEDIUM", "LOW"}


def calculate_priority(safety_impact, production_impact, asset_criticality=None):
    """Determine P1-P4 priority from safety, production impact, and asset criticality (F-02)."""
    if safety_impact not in VALID_SAFETY:
        raise ValidationError(f"invalid safety_impact: {safety_impact}", rule_id="F-02")

    crit_raw = (
        "B" if asset_criticality is None else str(asset_criticality).strip().upper()
    )
    if crit_raw not in VALID_CRITICALITY:
        raise ValidationError(
            f"invalid asset criticality: {asset_criticality}", rule_id="F-02"
        )
    if crit_raw == "HIGH":
        crit = "A"
    elif crit_raw == "MEDIUM":
        crit = "B"
    elif crit_raw == "LOW":
        crit = "C"
    else:
        crit = crit_raw

    if safety_impact == "major" or production_impact == "line_down":
        return "P1"
    if safety_impact == "minor" or crit == "A" or production_impact == "partial":
        return "P2"
    if production_impact not in {"none", "partial", "line_down"}:
        return "P4"
    if (
        asset_criticality is None
        and safety_impact == "none"
        and production_impact == "none"
    ):
        return "P4"
    if crit == "B":
        return "P3"
    return "P4"


def calculate_due_by(created_at, priority):
    """Compute SLA due timestamp from creation time and priority tier (R-02)."""
    if priority not in VALID_PRIORITIES:
        raise ValidationError(f"invalid priority: {priority}", rule_id="R-02")
    deltas = {
        "P1": timedelta(minutes=P1_RESPONSE_MIN),
        "P2": timedelta(hours=P2_RESPONSE_HOURS),
        "P3": timedelta(hours=P3_RESPONSE_HOURS),
        "P4": timedelta(days=P4_RESPONSE_WORKDAYS),
    }
    return created_at + deltas[priority]


def update_priority(work_order, new_priority):
    """Update priority and recalculate due_by unless work order is closed (R-01)."""
    if work_order.status == "closed":
        raise InvalidTransitionError(
            "cannot change priority on a closed work order", rule_id="R-01"
        )
    if new_priority not in VALID_PRIORITIES:
        raise ValidationError(f"invalid priority: {new_priority}", rule_id="R-01")
    work_order.priority = new_priority
    if work_order.created_at is not None:
        work_order.due_by = calculate_due_by(work_order.created_at, new_priority)
    return work_order