def check_sla(work_order, request, current_time):

    if request.priority not in ["P1", "P2"]:
        return None

    if work_order.started_at is not None:
        return None

    if current_time >= work_order.due_by:

        if request.priority == "P1":
            response_target = "30 minutes"
        else:
            response_target = "2 hours"

        return (
            f"Notify maintenance supervisor: "
            f"{request.priority} work order {work_order.wo_id} "
            f"was not started within {response_target}"
        )

    return None