from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timezone

from mfg_cp06.models.asset_request import Asset
from mfg_cp06.models.work_order import Technician, WorkOrder
from mfg_cp06.services.dispatch_mttr import select_technician

VALID_SKILLS = {"electrical", "mechanical", "hydraulic", "instrumentation"}

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "new": {"assigned"},
    "assigned": {"in_progress", "waiting_parts"},
    "in_progress": {"waiting_parts", "completed"},
    "waiting_parts": {"in_progress"},
    "completed": {"closed"},
    "closed": set(),
}


def transition_status(
    work_order: WorkOrder,
    new_status: str,
    timestamp: datetime | None = None,
) -> WorkOrder:
    """Advance work order along valid lifecycle states (F-03)."""
    target = new_status.strip().lower()
    allowed = ALLOWED_TRANSITIONS.get(work_order.status, set())
    if target not in allowed:
        raise ValueError(f"Cannot transition work order from '{work_order.status}' to '{target}'")

    now = timestamp or datetime.now(timezone.utc)
    if target == "in_progress" and work_order.started_at is None:
        work_order.started_at = now
    elif target == "completed":
        work_order.completed_at = now
    elif target == "closed":
        work_order.closed_at = now

    work_order.status = target
    return work_order


def dispatch_work_order(
    work_order: WorkOrder,
    asset: Asset,
    technicians: Iterable[Technician],
    active_shift: str,
    open_work_orders: Iterable[WorkOrder] = (),
) -> WorkOrder:
    """Assign a qualified on-shift technician and move status to 'assigned' (F-04)."""
    skill = work_order.skill_required.strip().lower()
    if skill not in VALID_SKILLS:
        raise ValueError(f"Unsupported skill_required: {work_order.skill_required}")

    chosen = select_technician(
        technicians=technicians,
        skill_required=skill,
        asset_zone=asset.zone,
        active_shift=active_shift,
        open_work_orders=open_work_orders,
    )
    if chosen is None:
        raise LookupError(f"No on-shift technician available with skill '{skill}'")

    work_order.technician_id = chosen.tech_id
    if work_order.status == "new":
        transition_status(work_order, "assigned")
    return work_order


def confirm_lockout_tagout(work_order: WorkOrder, lock_number: str) -> WorkOrder:
    """Record hazardous energy isolation confirmation and lock number (F-05)."""
    cleaned = lock_number.strip()
    if not cleaned:
        raise ValueError("lock_number is required to confirm lock-out tag-out")
    work_order.lock_out_confirmed = True
    work_order.lock_number = cleaned
    return work_order