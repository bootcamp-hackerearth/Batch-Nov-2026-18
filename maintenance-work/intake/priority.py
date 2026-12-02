from datetime import timedelta

from config import (
    P1_RESPONSE_MIN,
    P2_RESPONSE_HOURS,
    P3_RESPONSE_HOURS,
    P4_RESPONSE_WORKDAY
)


def calculate_priority(safety_impact, production_impact, criticality):

    if safety_impact == "major" or production_impact == "line_down":
        return "P1"

    elif safety_impact == "minor" or production_impact == "partial":
        return "P2"

    elif criticality == "A":
        return "P2"

    elif safety_impact == "none" and production_impact == "none":
        return "P3"

    else:
        return "P4"
    

def calculate_priority(safety_impact, production_impact, criticality):

    if safety_impact == "major" or production_impact == "line_down":
        return "P1"

    elif safety_impact == "minor" or production_impact == "partial":
        return "P2"

    elif criticality == "A":
        return "P2"

    elif safety_impact == "none" and production_impact == "none":
        return "P3"

    else:
        return "P4"


def calculate_due_by(priority, created_at):

    if priority == "P1":
        return created_at + timedelta(minutes=P1_RESPONSE_MIN)

    elif priority == "P2":
        return created_at + timedelta(hours=P2_RESPONSE_HOURS)

    elif priority == "P3":
        return created_at + timedelta(hours=P3_RESPONSE_HOURS)

    elif priority == "P4":
        due_by = created_at
        working_days = 0

        while working_days < P4_RESPONSE_WORKDAY:
            due_by += timedelta(days=1)

            if due_by.weekday() < 5:
                working_days += 1

        return due_by

    else:
        raise ValueError("Invalid priority")