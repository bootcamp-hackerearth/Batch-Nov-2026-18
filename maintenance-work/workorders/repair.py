from datetime import datetime, timezone

from errors import RepairRecordError, ValidationError
from workorders.lifecycle import require_matching_asset, transition_status


def complete_work_order(work_order, action_taken, now=None):
    """Mark an in-progress repair as completed (F-03)."""
    clean_action = action_taken.strip()
    if not clean_action:
        raise ValidationError("action_taken cannot be empty", rule_id="F-06")

    transition_status(work_order, "completed")
    work_order.action_taken = clean_action
    work_order.completed_at = now if now is not None else datetime.now(timezone.utc)
    return work_order


def _validate_repair_record(work_order, asset, repair_record):
    """Validate repair record fields, asset cause code, downtime, and root cause."""
    if repair_record is None:
        raise RepairRecordError(
            "cannot close work order without a repair record", rule_id="R-05"
        )

    if repair_record.wo_id != work_order.wo_id:
        raise RepairRecordError(
            f"repair record wo_id {repair_record.wo_id!r} does not match {work_order.wo_id!r}",
            rule_id="R-05",
        )

    if not repair_record.action_taken.strip():
        raise ValidationError(
            "repair record action_taken cannot be empty", rule_id="F-06"
        )

    if not repair_record.closed_by.strip():
        raise RepairRecordError(
            "repair record closed_by cannot be empty", rule_id="F-06"
        )

    if repair_record.cause_code not in asset.cause_codes:
        raise RepairRecordError(
            f"cause_code {repair_record.cause_code!r} is not valid for asset {asset.asset_id}",
            rule_id="R-05",
        )

    if repair_record.downtime_min < 0:
        raise ValidationError("downtime_min must be 0 or more", rule_id="R-06")

    if work_order.priority in {"P1", "P2"}:
        root_cause = repair_record.root_cause_text or ""
        if not root_cause.strip():
            raise RepairRecordError(
                f"root_cause_text is required for {work_order.priority} work orders",
                rule_id="F-06",
            )


@require_matching_asset("R-05")
def close_work_order(work_order, asset, repair_record, now=None):
    """Close a completed work order only after validating its repair record (F-06, R-05, R-06)."""
    _validate_repair_record(work_order, asset, repair_record)
    transition_status(work_order, "closed")
    work_order.closed_at = now if now is not None else datetime.now(timezone.utc)
    return repair_record


def close_work_order_with_repair(
    work_order,
    asset,
    request_or_repair,
    repair_record=None,
    now=None,
    closed_at=None,
    prior_repairs=None,
    window_days=7,
):
    """Close a work order with its repair record and return (work_order, is_repeat)."""
    from reports.repeats import has_repeat_failure

    if work_order.asset_id != asset.asset_id:
        raise ValidationError(
            f"work order asset {work_order.asset_id} does not match {asset.asset_id}",
            rule_id="R-05",
        )

    actual_record = repair_record if repair_record is not None else request_or_repair
    effective_closed_at = closed_at if closed_at is not None else now

    _validate_repair_record(work_order, asset, actual_record)

    if work_order.status == "in_progress":
        work_order.status = "completed"
        work_order.action_taken = actual_record.action_taken
        if work_order.completed_at is None:
            work_order.completed_at = (
                effective_closed_at
                if effective_closed_at is not None
                else datetime.now(timezone.utc)
            )

    transition_status(work_order, "closed")
    work_order.closed_at = (
        effective_closed_at
        if effective_closed_at is not None
        else datetime.now(timezone.utc)
    )

    is_repeat = False
    if prior_repairs:
        is_repeat = has_repeat_failure(
            actual_record.cause_code,
            work_order.closed_at,
            prior_repairs,
            window_days=window_days,
        )
    return work_order, is_repeat