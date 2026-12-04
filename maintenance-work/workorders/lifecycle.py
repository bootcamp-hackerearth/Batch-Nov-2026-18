from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _loader import load_mod

WorkOrder = load_mod("models.py", "mw_models").WorkOrder

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "new": {"assigned"},
    "assigned": {"in_progress", "waiting_parts"},
    "in_progress": {"waiting_parts", "completed"},
    "waiting_parts": {"in_progress"},
    "completed": {"closed"},
    "closed": set(),
}


def transition_work_order(
    work_order: WorkOrder,
    new_status: str,
    timestamp: datetime | None = None,
) -> WorkOrder:
    target = new_status.strip().lower()
    if target not in ALLOWED_TRANSITIONS.get(work_order.status, set()):
        raise ValueError(f"Invalid transition from '{work_order.status}' to '{target}'")
    now = timestamp or datetime.now(timezone.utc)
    if target == "in_progress" and work_order.started_at is None:
        work_order.started_at = now
    elif target == "completed":
        work_order.completed_at = now
    elif target == "closed":
        work_order.closed_at = now
    work_order.status = target
    return work_order
