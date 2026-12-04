from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from config import P1_RESPONSE_MIN, P2_RESPONSE_HOURS, P3_RESPONSE_HOURS, P4_RESPONSE_WORKDAYS
from _loader import load_mod

WorkOrder = load_mod("models.py", "mw_models").WorkOrder


def calculate_due_by(created_at: datetime, priority: str) -> datetime:
    code = priority.strip().upper()
    if code == "P1":
        return created_at + timedelta(minutes=P1_RESPONSE_MIN)
    if code == "P2":
        return created_at + timedelta(hours=P2_RESPONSE_HOURS)
    if code == "P3":
        return created_at + timedelta(hours=P3_RESPONSE_HOURS)
    if code == "P4":
        remaining = P4_RESPONSE_WORKDAYS
        current = created_at
        while remaining > 0:
            current += timedelta(days=1)
            if current.weekday() < 5:
                remaining -= 1
        return current
    raise ValueError(f"Unsupported priority: {priority}")


def monitor_unstarted_p1_sla(
    work_orders: Iterable[WorkOrder],
    now: datetime,
    sla_minutes: int | None = None,
) -> list[str]:
    threshold = timedelta(minutes=P1_RESPONSE_MIN if sla_minutes is None else sla_minutes)
    alerts: list[str] = []
    for wo in work_orders:
        if wo.status == "closed" or wo.started_at is not None:
            continue
        is_overdue = False
        if wo.due_by is not None:
            is_overdue = now > wo.due_by
        elif threshold.total_seconds() == 0:
            is_overdue = True
        if is_overdue:
            alerts.append(f"SLA BREACH: {wo.wo_id} on asset {wo.asset_id} not started")
    return alerts
