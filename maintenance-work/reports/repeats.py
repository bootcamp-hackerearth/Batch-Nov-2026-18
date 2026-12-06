from datetime import datetime
from typing import Any

from config import REPEAT_WINDOW_DAYS


def find_repeat_failures(
    work_orders: list[Any],
    repair_records: list[Any],
    requests: list[Any],
    window_days: int = REPEAT_WINDOW_DAYS
) -> list[dict[str, Any]]:

    repair_by_wo = {
        record.wo_id: record
        for record in repair_records
    }

    request_by_id = {
        request.request_id: request
        for request in requests
    }

    failures: dict[
        tuple[str, str],
        list[tuple[str, datetime]]
    ] = {}

    for work_order in work_orders:

        if work_order.status != "closed":
            continue

        repair = repair_by_wo.get(work_order.wo_id)
        request = request_by_id.get(work_order.request_id)

        if repair is None or request is None:
            continue

        key = (work_order.asset_id, repair.cause_code)

        if key not in failures:
            failures[key] = []

        failures[key].append((
            work_order.wo_id,
            request.created_at
        ))

    repeat_failures: list[dict[str, Any]] = []

    for (asset_id, cause_code), records in failures.items():

        records.sort(key=lambda record: record[1])

        repeated_work_orders: set[str] = set()

        for i in range(len(records)):

            for j in range(i + 1, len(records)):

                difference = records[j][1] - records[i][1]

                if difference.days <= window_days:
                    repeated_work_orders.add(records[i][0])
                    repeated_work_orders.add(records[j][0])

        if repeated_work_orders:

            repeat_failures.append({
                "asset_id": asset_id,
                "cause_code": cause_code,
                "wo_ids": sorted(repeated_work_orders)
            })

    return repeat_failures