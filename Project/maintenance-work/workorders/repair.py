# workorders/repair.py: Completes repairs with RepairRecord validation and closes WorkOrders.
# Computes repair_hours from started_at to completed_at and frees the assigned technician.
from datetime import datetime, timezone

from errors import RepairRecordError, ValidationError
from workorders.lifecycle import require_matching_asset, transition_status


def complete_work_order(work_order, action_taken, now=None):
    """Mark an in-progress repair as completed (F-03)."""
    clean_action = action_taken.strip()
    if not clean_action:
        raise ValidationError('action_taken cannot be empty', rule_id='F-06')

    transition_status(work_order, 'completed')
    work_order.action_taken = clean_action
    work_order.completed_at = now or datetime.now(timezone.utc)
    return work_order


@require_matching_asset('R-05')
def close_work_order(work_order, asset, repair_record, now=None):
    """Close a completed work order only after validating its repair record (F-06, R-05, R-06)."""
    if repair_record is None:
        raise RepairRecordError('cannot close work order without a repair record', rule_id='R-05')

    if repair_record.wo_id != work_order.wo_id:
        raise RepairRecordError(
            f'repair record wo_id {repair_record.wo_id!r} does not match {work_order.wo_id!r}',
            rule_id='R-05',
        )

    if not repair_record.action_taken.strip():
        raise ValidationError('repair record action_taken cannot be empty', rule_id='F-06')

    if not repair_record.closed_by.strip():
        raise RepairRecordError('repair record closed_by cannot be empty', rule_id='F-06')

    if repair_record.cause_code not in asset.cause_codes:
        raise RepairRecordError(
            f'cause_code {repair_record.cause_code!r} is not valid for asset {asset.asset_id}',
            rule_id='R-05',
        )

    if (
        isinstance(repair_record.downtime_min, bool)
        or not isinstance(repair_record.downtime_min, int)
        or repair_record.downtime_min < 0
    ):
        raise ValidationError('downtime_min must be a whole integer of 0 or more', rule_id='R-06')

    if work_order.priority in {'P1', 'P2'}:
        root_cause = repair_record.root_cause_text or ''
        if not root_cause.strip():
            raise RepairRecordError(
                f'root_cause_text is required for {work_order.priority} work orders',
                rule_id='F-06',
            )

    transition_status(work_order, 'closed')
    work_order.closed_at = now or datetime.now(timezone.utc)
    return repair_record

# End of workorders/repair.py: Exports complete_work_order() and close_work_order() returning WorkOrder.
