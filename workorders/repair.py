from datetime import datetime, timezone

from models import RepairRecord
from workorders.lifecycle import close
from workorders.parts import consume_parts


def close_work_order(
    work_order,
    asset,
    priority,
    cause_code,
    action_taken,
    downtime_min,
    root_cause_text,
    closed_by,
    parts_used,
    stock,
):
    if work_order.status != "completed":
        raise ValueError(
            f"cannot close work order from status {work_order.status}"
        )
    if cause_code not in asset.cause_codes:
        raise ValueError("cause_code must belong to the asset cause list")
    if not action_taken:
        raise ValueError("action_taken is required")
    if (
        not isinstance(downtime_min, int)
        or isinstance(downtime_min, bool)
        or downtime_min < 0
    ):
        raise ValueError("downtime_min must be a whole number, 0 or more")
    if priority in {"P1", "P2"} and not root_cause_text:
        raise ValueError("root_cause_text is required for P1 and P2")

    repair_record = RepairRecord(
        wo_id=work_order.wo_id,
        cause_code=cause_code,
        action_taken=action_taken,
        downtime_min=downtime_min,
        root_cause_text=root_cause_text,
        closed_by=closed_by,
    )

    consume_parts(stock, parts_used)
    close(work_order, repair_record, asset)
    work_order.closed_at = datetime.now(timezone.utc)
    return repair_record
