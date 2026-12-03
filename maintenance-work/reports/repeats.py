from config import REPEAT_WINDOW_DAYS


def find_repeat_failures(
    work_orders: list,
    repair_records: list,
    requests: list,
    window_days: int = REPEAT_WINDOW_DAYS
) -> list[dict]:

    repair_by_wo = {
        record.wo_id: record
        for record in repair_records
    }

    request_by_id = {
        request.request_id: request
        for request in requests
    }

    failures = {}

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

        failures[key].append({
            "wo_id": work_order.wo_id,
            "created_at": request.created_at
        })

    repeat_failures = []

    for (asset_id, cause_code), records in failures.items():

        records.sort(key=lambda record: record["created_at"])

        repeated_work_orders = set()

        for i in range(len(records)):
            for j in range(i + 1, len(records)):

                difference = (
                    records[j]["created_at"] -
                    records[i]["created_at"]
                )

                if difference.days <= window_days:
                    repeated_work_orders.add(records[i]["wo_id"])
                    repeated_work_orders.add(records[j]["wo_id"])

        if repeated_work_orders:
            repeat_failures.append({
                "asset_id": asset_id,
                "cause_code": cause_code,
                "wo_ids": sorted(repeated_work_orders)
            })

    return repeat_failures