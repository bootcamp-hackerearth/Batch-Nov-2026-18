from datetime import timedelta

from config import (
    P1_RESPONSE_MIN,
    P2_RESPONSE_HOURS,
    P3_RESPONSE_HOURS,
    P4_RESPONSE_WORKDAYS,
)
from decorators import logged, timed
from exceptions import PriorityChangeNotAllowed, ResponseTargetError
from models import VALID_PRIORITIES


@logged
@timed
def update_priority(breakdown_request, new_priority, work_order=None):
    if work_order is not None and work_order.status == "closed":
        raise PriorityChangeNotAllowed(
            "priority cannot be changed after work order closure"
        )
    if new_priority not in VALID_PRIORITIES:
        raise ResponseTargetError("priority must be P1, P2, P3 or P4")

    breakdown_request.priority = new_priority
    return breakdown_request


@logged
@timed
def calculate_priority(safety_impact, production_impact, criticality):
    if safety_impact == "major" or production_impact == "line_down":
        priority = "P1"
    elif safety_impact == "minor" or production_impact == "partial":
        priority = "P2"
    elif criticality == "A":
        priority = "P2"
    elif production_impact == "none":
        priority = "P3"
    else:
        priority = "P4"

    return priority


@logged
@timed
def calculate_due_by(priority, created_at):
    if priority not in VALID_PRIORITIES:
        raise ResponseTargetError("priority must be P1, P2, P3 or P4")
    if priority == "P1":
        due_by = created_at + timedelta(minutes=P1_RESPONSE_MIN)
    elif priority == "P2":
        due_by = created_at + timedelta(hours=P2_RESPONSE_HOURS)
    elif priority == "P3":
        due_by = created_at + timedelta(hours=P3_RESPONSE_HOURS)
    else:
        due_by = _add_working_days(created_at, P4_RESPONSE_WORKDAYS)

    return due_by


def _add_working_days(start, days):
    while days > 0:
        start += timedelta(days=1)
        if start.weekday() < 5:
            days -= 1
    return start
