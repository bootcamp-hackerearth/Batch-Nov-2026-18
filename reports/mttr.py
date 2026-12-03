from decorators import logged, timed


@logged
@timed
def calculate_mttr(
    work_orders,
    repair_records,
    assets,
    period_start,
    period_end,
):
    asset_ids = {asset.asset_id for asset in assets}

    closed_work_orders = [
        work_order
        for work_order in work_orders
        if work_order.status == "closed"
        and work_order.asset_id in asset_ids
        and work_order.closed_at is not None
        and period_start <= work_order.closed_at <= period_end
    ]

    if not closed_work_orders:
        return 0

    downtime_by_work_order = {
        repair_record.wo_id: repair_record.downtime_min
        for repair_record in repair_records
    }

    total_downtime = sum(
        downtime_by_work_order.get(work_order.wo_id, 0)
        for work_order in closed_work_orders
    )

    return total_downtime / len(closed_work_orders)
