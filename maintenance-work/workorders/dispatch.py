from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _loader import load_mod

DispatchRuleError = load_mod("exceptions.py", "mw_exceptions").DispatchRuleError
models_mod = load_mod("models.py", "mw_models")
Asset, Technician, WorkOrder = models_mod.Asset, models_mod.Technician, models_mod.WorkOrder
transition_work_order = load_mod("workorders/lifecycle.py", "mw_wo_lifecycle").transition_work_order

OPEN_STATUSES = {"new", "assigned", "in_progress", "waiting_parts"}
VALID_SKILLS = {"electrical", "mechanical", "hydraulic", "instrumentation"}


def select_technician(
    technicians: Iterable[Technician],
    skill_required: str,
    asset_zone: str,
    active_shift: str,
    open_work_orders: Iterable[WorkOrder] = (),
) -> Technician:
    skill = skill_required.strip().lower()
    if skill not in VALID_SKILLS:
        raise DispatchRuleError(f"Unsupported skill_required: {skill_required}")
    zone = asset_zone.strip().lower()
    shift = active_shift.strip().lower()
    open_counts: dict[str, int] = defaultdict(int)
    for wo in open_work_orders:
        if wo.technician_id and wo.status in OPEN_STATUSES:
            open_counts[wo.technician_id] += 1
    eligible = [
        t for t in technicians
        if t.has_skill(skill) and t.shift.strip().lower() == shift
    ]
    if not eligible:
        raise DispatchRuleError(f"No technician on shift '{active_shift}' with skill '{skill}'")
    return min(
        eligible,
        key=lambda t: (
            0 if t.zone.strip().lower() == zone else 1,
            open_counts[t.tech_id],
            t.tech_id,
        ),
    )


def dispatch_work_order(
    work_order: WorkOrder,
    asset: Asset,
    technicians: Iterable[Technician],
    active_shift: str,
    open_work_orders: Iterable[WorkOrder] = (),
) -> WorkOrder:
    chosen = select_technician(
        technicians=technicians,
        skill_required=work_order.skill_required,
        asset_zone=asset.zone,
        active_shift=active_shift,
        open_work_orders=open_work_orders,
    )
    work_order.technician_id = chosen.tech_id
    if work_order.status == "new":
        transition_work_order(work_order, "assigned")
    return work_order
