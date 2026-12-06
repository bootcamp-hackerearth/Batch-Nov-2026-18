from datetime import datetime

from config import REPEAT_WINDOW_DAYS
from decorators import logged, timed
from models import RepairRecord, WorkOrder


@logged
@timed
def find_repeat_failures(
    work_orders: list[WorkOrder],
    repair_records: list[RepairRecord],
) -> list[RepairRecord]:
    work_orders_by_id = {
        work_order.wo_id: work_order for work_order in work_orders
    }

    failures: list[tuple[datetime, str, str, RepairRecord]] = []
    for repair_record in repair_records:
        work_order = work_orders_by_id.get(repair_record.wo_id)
        if (
            work_order is not None
            and work_order.is_closed()
            and work_order.closed_at is not None
        ):
            failures.append(
                (
                    work_order.closed_at,
                    work_order.asset_id,
                    repair_record.cause_code,
                    repair_record,
                )
            )

    failures.sort(key=lambda failure: failure[0])

    last_seen: dict[tuple[str, str], datetime] = {}
    repeats: list[RepairRecord] = []
    for closed_at, asset_id, cause_code, repair_record in failures:
        key = (asset_id, cause_code)
        previous_closed_at = last_seen.get(key)

        if (
            previous_closed_at is not None
            and (closed_at - previous_closed_at).days <= REPEAT_WINDOW_DAYS
        ):
            repeats.append(repair_record)

        last_seen[key] = closed_at

    return repeats
