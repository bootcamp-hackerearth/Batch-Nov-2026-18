from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _loader import load_mod

ClosureValidationError = load_mod("exceptions.py", "mw_exceptions").ClosureValidationError
models_mod = load_mod("models.py", "mw_models")
Asset, BreakdownRequest, RepairRecord, WorkOrder = (
    models_mod.Asset,
    models_mod.BreakdownRequest,
    models_mod.RepairRecord,
    models_mod.WorkOrder,
)
has_repeat_failure = load_mod("reports/repeats.py", "mw_reports_repeats").has_repeat_failure
transition_work_order = load_mod("workorders/lifecycle.py", "mw_wo_lifecycle").transition_work_order


def close_work_order_with_repair(
    work_order: WorkOrder,
    asset: Asset,
    request: BreakdownRequest,
    repair: RepairRecord,
    closed_at: datetime,
    prior_repairs: Iterable[tuple[RepairRecord, datetime]] = (),
    window_days: int | None = None,
) -> tuple[WorkOrder, bool]:
    if repair is None or repair.wo_id != work_order.wo_id:
        raise ClosureValidationError("RepairRecord wo_id must match work order wo_id (R-05)")
    if not asset.supports_cause(repair.cause_code):
        raise ClosureValidationError(f"Cause '{repair.cause_code}' not valid for asset '{asset.asset_id}'")
    if not repair.action_taken.strip():
        raise ClosureValidationError("action_taken is required to close work order")
    if repair.downtime_min < 0:
        raise ClosureValidationError("downtime_min must be >= 0 (R-06)")
    if request.priority in {"P1", "P2"} and not (repair.root_cause_text and repair.root_cause_text.strip()):
        raise ClosureValidationError(f"root_cause_text required for {request.priority} work orders")

    repeat_flag = has_repeat_failure(
        cause_code=repair.cause_code,
        event_time=closed_at,
        prior_repairs=prior_repairs,
        window_days=window_days,
    )
    if work_order.status != "completed":
        transition_work_order(work_order, "completed", timestamp=closed_at)
    transition_work_order(work_order, "closed", timestamp=closed_at)
    return work_order, repeat_flag
