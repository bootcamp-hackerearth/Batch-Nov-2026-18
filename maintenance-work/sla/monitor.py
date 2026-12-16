def check_sla(work_order, request, current_time) -> str | None:

    # Only P1 and P2 require supervisor notification.
    if request.priority not in ["P1", "P2"]:
        return None

    # No breach if work has already started.
    if work_order.started_at is not None:
        return None

    # Check whether the response deadline has passed.
    if current_time >= work_order.due_by:

        if request.priority == "P1":
            return (
                f"Notify maintenance supervisor: "
                f"P1 work order {work_order.wo_id} "
                f"was not started within 30 minutes"
            )

        if request.priority == "P2":
            return (
                f"Notify maintenance supervisor: "
                f"P2 work order {work_order.wo_id} "
                f"was not started within 2 hours"
            )

    return None