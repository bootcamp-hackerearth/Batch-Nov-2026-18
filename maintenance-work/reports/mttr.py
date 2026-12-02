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