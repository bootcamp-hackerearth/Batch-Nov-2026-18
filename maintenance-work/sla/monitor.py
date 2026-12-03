def check_sla(work_order, request, current_time):

    if request.priority != "P1":
        return None

    if work_order.started_at is not None:
        return None

    if current_time >= work_order.due_by:
        return (
            f"Notify maintenance supervisor: "
            f"P1 work order {work_order.wo_id} "
            f"was not started within 30 minutes"
        )

    return None