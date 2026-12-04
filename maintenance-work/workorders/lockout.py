from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _loader import load_mod

LockoutSafetyError = load_mod("exceptions.py", "mw_exceptions").LockoutSafetyError
models_mod = load_mod("models.py", "mw_models")
Asset, WorkOrder = models_mod.Asset, models_mod.WorkOrder
transition_work_order = load_mod("workorders/lifecycle.py", "mw_wo_lifecycle").transition_work_order


def confirm_lockout(work_order: WorkOrder, lock_number: str) -> WorkOrder:
    cleaned = lock_number.strip()
    if not cleaned:
        raise LockoutSafetyError("lock_number cannot be empty")
    work_order.lock_out_confirmed = True
    work_order.lock_number = cleaned
    return work_order


def start_work_order_safely(
    work_order: WorkOrder,
    asset: Asset,
    timestamp: datetime | None = None,
) -> WorkOrder:
    if asset.requires_lockout() and not work_order.lock_out_confirmed:
        raise LockoutSafetyError(f"LOTO confirmation required before starting {asset.asset_id}")
    return transition_work_order(work_order, "in_progress", timestamp=timestamp)
