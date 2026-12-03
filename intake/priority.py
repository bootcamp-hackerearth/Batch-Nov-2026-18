from datetime import timedelta

from config import (
    P1_RESPONSE_MIN,
    P2_RESPONSE_HOURS,
    P3_RESPONSE_HOURS,
    P4_RESPONSE_WORKDAYS,
)


def calculate_priority(safety_impact, production_impact, criticality, created_at):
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

    if priority == "P1":
        due_by = created_at + timedelta(minutes=P1_RESPONSE_MIN)
    elif priority == "P2":
        due_by = created_at + timedelta(hours=P2_RESPONSE_HOURS)
    elif priority == "P3":
        due_by = created_at + timedelta(hours=P3_RESPONSE_HOURS)
    else:
        due_by = created_at + timedelta(days=P4_RESPONSE_WORKDAYS)

    return priority, due_by
