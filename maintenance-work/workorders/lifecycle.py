from datetime import datetime, timezone

from exceptions import InvalidTransitionError, RepairRecordError
from workorders.lockout import validate_lockout


def assign(work_order, technician_id):
    if work_order.status != "new":
        raise InvalidTransitionError(
            f"cannot assign work order from status {work_order.status}"
        )

    work_order.status = "assigned"
    work_order.technician_id = technician_id
    return work_order


def start(work_order, asset):
    if work_order.status != "assigned":
        raise InvalidTransitionError(
            f"cannot start work order from status {work_order.status}"
        )

    validate_lockout(asset, work_order)

    work_order.status = "in_progress"
    if work_order.started_at is None:
        work_order.started_at = datetime.now(timezone.utc)
    return work_order


def request_parts(work_order):
    if work_order.status != "in_progress":
        raise InvalidTransitionError(
            f"cannot request parts from status {work_order.status}"
        )

    work_order.status = "waiting_parts"
    return work_order


def resume(work_order):
    if work_order.status != "waiting_parts":
        raise InvalidTransitionError(
            f"cannot resume work order from status {work_order.status}"
        )

    work_order.status = "in_progress"
    return work_order


def complete(work_order):
    if work_order.status != "in_progress":
        raise InvalidTransitionError(
            f"cannot complete work order from status {work_order.status}"
        )

    work_order.status = "completed"
    if work_order.completed_at is None:
        work_order.completed_at = datetime.now(timezone.utc)
    return work_order


def close(work_order, repair_record, asset):
    if work_order.status != "completed":
        raise InvalidTransitionError(
            f"cannot close work order from status {work_order.status}"
        )
    if repair_record is None or repair_record.wo_id != work_order.wo_id:
        raise RepairRecordError(
            "a matching repair record is required to close work order"
        )
    if repair_record.cause_code not in asset.cause_codes:
        raise RepairRecordError("cause_code must belong to the asset cause list")

    work_order.status = "closed"
    if work_order.closed_at is None:
        work_order.closed_at = datetime.now(timezone.utc)
    return work_order
