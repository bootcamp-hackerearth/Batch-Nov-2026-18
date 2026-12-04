from datetime import date, datetime


def calculate_mttr(downtime_values):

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
    work_orders,
    repair_records,
    assets,
    asset_class=None,
    from_date=None,
    to_date=None
):
    if from_date and to_date:
        start_date = from_date.date() if isinstance(from_date, datetime) else from_date
        end_date = to_date.date() if isinstance(to_date, datetime) else to_date

        if start_date > end_date:
            raise ValueError("From date cannot be after To date")

    downtime_values = []

    for work_order in work_orders:

        if work_order.status != "closed":
            continue

        if work_order.closed_at is None:
            continue

        # Check asset class when a class filter is given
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

        # Check the date range
        closed_date = work_order.closed_at.date()

        if from_date:
            start_date = from_date.date() if isinstance(from_date, datetime) else from_date

            if closed_date < start_date:
                continue

        if to_date:
            end_date = to_date.date() if isinstance(to_date, datetime) else to_date

            if closed_date > end_date:
                continue

        # Find the repair record for this work order
        for record in repair_records:
            if record.wo_id == work_order.wo_id:
                downtime_values.append(record.downtime_min)
                break

    return calculate_mttr(downtime_values)