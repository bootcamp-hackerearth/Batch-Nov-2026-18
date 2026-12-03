def calculate_mttr(repair_records, closed_work_orders):

    total_downtime = 0

    for record in repair_records:
        if record.wo_id in closed_work_orders:
            total_downtime += record.downtime_min

    if len(closed_work_orders) == 0:
        return 0

    return total_downtime / len(closed_work_orders)