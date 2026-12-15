from datetime import timedelta
from flask import current_app


def calculate_priority(safety_impact, production_impact, asset_criticality):
    if safety_impact == "major" or production_impact == "line_down":
        return "P1"
    if safety_impact == "minor" or production_impact == "partial":
        return "P2"
    if asset_criticality == "A":
        return "P2"
    if production_impact == "none":
        return "P3"
    return "P4"


def _add_workdays(start, workdays):
    current = start
    added = 0
    while added < workdays:
        current += timedelta(days=1)
        if current.weekday() < 5:
            added += 1
    return current


def calculate_due_by(created_at, priority):
    cfg = current_app.config
    if priority == "P1":
        return created_at + timedelta(minutes=cfg.get("P1_RESPONSE_MIN", 30))
    if priority == "P2":
        return created_at + timedelta(hours=cfg.get("P2_RESPONSE_HOURS", 2))
    if priority == "P3":
        return created_at + timedelta(hours=cfg.get("P3_RESPONSE_HOURS", 8))
    return _add_workdays(created_at, cfg.get("P4_RESPONSE_WORKDAYS", 3))
