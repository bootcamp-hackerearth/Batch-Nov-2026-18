from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta

from mfg_cp06.config import REPEAT_WINDOW_DAYS
from mfg_cp06.models.asset_request import Asset, BreakdownRequest
from mfg_cp06.models.repair_part import RepairRecord
from mfg_cp06.models.work_order import WorkOrder
from mfg_cp06.services.work_order_ops import transition_status


def start_work_order(
    work_order: WorkOrder,
    asset: Asset,
    timestamp: datetime | None = None,
) -> WorkOrder:
    """
    Start a work order, enforcing R-04: lock_out_confirmed must be True before
    starting work on electrical, mechanical, or hydraulic assets.
    """
    if asset.requires_lockout() and not work_order.lock_out_confirmed:
        raise PermissionError(
            f"Lock-out must be confirmed before starting work on asset {asset.asset_id}"
        )
    return transition_status(work_order, "in_progress", timestamp=timestamp)


def is_repeat_failure(
    asset_id: str,
    cause_code: str,
    event_time: datetime,
    prior_repairs: Iterable[tuple[RepairRecord, datetime]],
    window_days: int | None = None,
) -> bool:
    """
    Check R-07: True if the same asset and cause_code occurred within
    window_days (default REPEAT_WINDOW_DAYS = 30 days) prior to event_time.
    """
    days = REPEAT_WINDOW_DAYS if window_days is None else window_days
    cutoff = event_time - timedelta(days=days)
    target_cause = cause_code.strip()

    for record, recorded_at in prior_repairs:
        if (
            record.cause_code.strip() == target_cause
            and cutoff <= recorded_at <= event_time
        ):
            return True
    return False


def close_work_order(
    work_order: WorkOrder,
    asset: Asset,
    request: BreakdownRequest,
    repair: RepairRecord,
    closed_at: datetime,
    prior_repairs: Iterable[tuple[RepairRecord, datetime]] = (),
    window_days: int | None = None,
) -> tuple[WorkOrder, bool]:
    """
    Validate and close a work order (F-06, R-05, R-06, R-07).
    Returns (closed_work_order, repeat_failure_flag).
    """
    if repair is None or repair.wo_id != work_order.wo_id:
        raise ValueError("A matching RepairRecord is required to close a work order (R-05)")

    if not asset.supports_cause(repair.cause_code):
        raise ValueError(
            f"cause_code '{repair.cause_code}' is not valid for asset '{asset.asset_id}'"
        )

    if not repair.action_taken.strip():
        raise ValueError("action_taken is required when closing a work order")

    if not isinstance(repair.downtime_min, int) or isinstance(repair.downtime_min, bool) or repair.downtime_min < 0:
        raise ValueError("downtime_min must be an integer >= 0 (R-06)")

    if request.priority in {"P1", "P2"} and not (repair.root_cause_text and repair.root_cause_text.strip()):
        raise ValueError(f"root_cause_text is required for priority {request.priority}")

    repeat_flag = is_repeat_failure(
        asset_id=asset.asset_id,
        cause_code=repair.cause_code,
        event_time=closed_at,
        prior_repairs=prior_repairs,
        window_days=window_days,
    )

    transition_status(work_order, "completed", timestamp=closed_at)
    transition_status(work_order, "closed", timestamp=closed_at)
    return work_order, repeat_flag