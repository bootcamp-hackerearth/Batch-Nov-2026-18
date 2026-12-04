from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _loader import load_mod

models_mod = load_mod("models.py", "mw_models")
RepairRecord, WorkOrder = models_mod.RepairRecord, models_mod.WorkOrder


def calculate_mttr(
    closed_work_orders: Iterable[WorkOrder],
    repair_records: Iterable[RepairRecord],
) -> float:
    closed_ids = {wo.wo_id for wo in closed_work_orders if wo.status == "closed"}
    if not closed_ids:
        return 0.0
    downtime_map = {
        rec.wo_id: rec.downtime_min
        for rec in repair_records
        if rec.wo_id in closed_ids
    }
    total_downtime = sum(downtime_map.get(wo_id, 0) for wo_id in closed_ids)
    return round(total_downtime / len(closed_ids), 2)
