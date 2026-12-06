from datetime import date, datetime
from typing import Any


def calculate_mttr(
    downtime_values: list[int]
) -> dict[str, float | int]:

    if not downtime_values:
        return {
            "mttr_min": 0,
            "count": 0
        }

    total_downtime = sum(downtime_values)
    count = len(downtime_values)

    return {
        "mttr_min": total_downtime / count,
        "count": count
    }


def calculate_mttr_report(
    work_orders: list[Any],
    repair_records: list[Any],
    assets: list[Any],
    asset_class: str | None = None,
    from_date: date | datetime | None = None,
    to_date: date | datetime | None = None
) -> dict[str, float | int]:

    start_date = (
        from_date.date()
        if isinstance(from_date, datetime)
        else from_date
    )

    end_date = (
        to_date.date()
        if isinstance(to_date, datetime)
        else to_date
    )

    if start_date and end_date and start_date > end_date:
        raise ValueError("From date cannot be after To date")

    downtime_values: list[int] = []

    for work_order in work_orders:

        if work_order.status != "closed":
            continue

        if work_order.closed_at is None:
            continue

        if asset_class:
            asset = None

            for item in assets:
                if item.asset_id == work_order.asset_id:
                    asset = item
                    break

            if asset is None:
                continue

            if asset.criticality.upper() != asset_class.upper():
                continue

        closed_date = work_order.closed_at.date()

        if start_date and closed_date < start_date:
            continue

        if end_date and closed_date > end_date:
            continue

        for record in repair_records:
            if record.wo_id == work_order.wo_id:
                downtime_values.append(record.downtime_min)
                break

    return calculate_mttr(downtime_values)