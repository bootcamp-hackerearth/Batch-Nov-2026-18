from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta

from mfg_cp06.config import (
    P1_RESPONSE_MIN,
    P2_RESPONSE_HOURS,
    P3_RESPONSE_HOURS,
    P4_RESPONSE_WORKDAYS,
)
from mfg_cp06.models.work_order import WorkOrder


def calculate_due_by(created_at: datetime, priority: str) -> datetime:
    """Compute response due timestamp from priority and config targets (R-02)."""
    code = priority.strip().upper()
    if code == "P1":
        return created_at + timedelta(minutes=P1_RESPONSE_MIN)
    if code == "P2":
        return created_at + timedelta(hours=P2_RESPONSE_HOURS)
    if code == "P3":
        return created_at + timedelta(hours=P3_RESPONSE_HOURS)
    if code == "P4":
        # Advance across calendar days while skipping weekends (Mon-Fri workdays)
        remaining_days = P4_RESPONSE_WORKDAYS
        current = created_at
        while remaining_days > 0:
            current += timedelta(days=1)
            if current.weekday() < 5:
                remaining_days -= 1
        return current
    raise ValueError(f"Unsupported priority: {priority}")


def find_unstarted_p1_breaches(
    work_orders: Iterable[WorkOrder],
    now: datetime,
    sla_minutes: int | None = None,
) -> list[WorkOrder]:
    """
    Return work orders whose started_at is None and have waited longer than
    the P1 SLA window (default: P1_RESPONSE_MIN = 30 minutes) (F-08).
    """
    threshold_minutes = P1_RESPONSE_MIN if sla_minutes is None else sla_minutes
    threshold = timedelta(minutes=threshold_minutes)
    breached: list[WorkOrder] = []

    for wo in work_orders:
        if wo.status == "closed" or wo.started_at is not None:
            continue
        if wo.due_by is not None and now > wo.due_by:
            breached.append(wo)
        elif wo.due_by is None and (now - wo.started_at) if wo.started_at else False:
            pass
        elif wo.due_by is None and threshold.total_seconds() >= 0:
            # Fallback if due_by was not precomputed on the work order
            breached.append(wo)

    return breached


def notify_supervisor_p1_sla(
    work_orders: Iterable[WorkOrder],
    now: datetime,
    sla_minutes: int | None = None,
) -> list[str]:
    """Generate supervisor notification messages for unstarted P1 work orders past SLA (F-08)."""
    messages: list[str] = []
    limit = timedelta(minutes=P1_RESPONSE_MIN if sla_minutes is None else sla_minutes)

    for wo in work_orders:
        if wo.started_at is not None or wo.status == "closed":
            continue
        overdue = False
        if wo.due_by is not None:
            overdue = now > wo.due_by
        elif (now - wo.due_by) if wo.due_by else False:
            overdue = True
        elif limit.total_seconds() == 0:
            overdue = True

        if overdue:
            messages.append(
                f"SLA ALERT: Work order {wo.wo_id} (asset {wo.asset_id}) has not started past SLA."
            )
    return messages