from datetime import datetime, timedelta

from config import (
    P1_RESPONSE_MIN,
    P2_RESPONSE_HOURS,
    P3_RESPONSE_HOURS,
    P4_RESPONSE_WORKDAYS,
)


def calculate_priority(
    safety_impact: str,
    production_impact: str,
    criticality: str,
) -> str:
    """Calculate breakdown priority using the required impact matrix."""
    if safety_impact == "major" or production_impact == "line_down":
        return "P1"
    if safety_impact == "minor" or production_impact == "partial":
        return "P2"
    if safety_impact == "none" and production_impact == "none" and criticality == "A":
        return "P2"
    if safety_impact == "none" and production_impact == "none":
        return "P3"
    return "P4"


def calculate_due_by(priority: str, created_at: datetime) -> datetime:
    """Calculate the response deadline for a breakdown request."""
    if priority == "P1":
        return created_at + timedelta(minutes=P1_RESPONSE_MIN)
    if priority == "P2":
        return created_at + timedelta(hours=P2_RESPONSE_HOURS)
    if priority == "P3":
        return created_at + timedelta(hours=P3_RESPONSE_HOURS)
    if priority == "P4":
        due_by = created_at
        working_days = 0
        while working_days < P4_RESPONSE_WORKDAYS:
            due_by += timedelta(days=1)
            if due_by.weekday() < 5:
                working_days += 1
        return due_by
    raise ValueError("Invalid priority")


