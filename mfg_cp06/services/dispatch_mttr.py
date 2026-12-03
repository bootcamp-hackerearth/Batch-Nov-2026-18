from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from mfg_cp06.models.repair_part import RepairRecord
from mfg_cp06.models.work_order import Technician, WorkOrder

OPEN_STATUSES = {"new", "assigned", "in_progress", "waiting_parts"}


def select_technician(
    technicians: Iterable[Technician],
    skill_required: str,
    asset_zone: str,
    active_shift: str,
    open_work_orders: Iterable[WorkOrder] = (),
) -> Technician | None:
    """
    Pure dispatch selection (F-04, R-03):
    1. Qualified skill and currently on shift
    2. Same zone preferred over different zone
    3. Fewest open work orders (tie-broken by tech_id)
    """
    target_skill = skill_required.strip().lower()
    target_zone = asset_zone.strip().lower()
    target_shift = active_shift.strip().lower()

    open_counts: dict[str, int] = defaultdict(int)
    for wo in open_work_orders:
        if wo.technician_id and wo.status in OPEN_STATUSES:
            open_counts[wo.technician_id] += 1

    eligible = [
        tech
        for tech in technicians
        if tech.has_skill(target_skill) and tech.shift.strip().lower() == target_shift
    ]
    if not eligible:
        return None

    return min(
        eligible,
        key=lambda tech: (
            0 if tech.zone.strip().lower() == target_zone else 1,
            open_counts[tech.tech_id],
            tech.tech_id,
        ),
    )


def calculate_mttr(
    closed_work_orders: Iterable[WorkOrder],
    repair_records: Iterable[RepairRecord],
) -> float:
    """Compute Mean Time to Repair (MTTR) as sum(downtime_min) / count(closed WOs) (F-07)."""
    closed_ids = {wo.wo_id for wo in closed_work_orders if wo.status == "closed"}
    if not closed_ids:
        return 0.0

    downtime_by_wo = {
        rec.wo_id: rec.downtime_min
        for rec in repair_records
        if rec.wo_id in closed_ids
    }
    total_downtime = sum(downtime_by_wo.get(wo_id, 0) for wo_id in closed_ids)
    return round(total_downtime / len(closed_ids), 2)