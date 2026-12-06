def confirm_lockout(work_order, lock_number):

    if work_order.status != "assigned":
        raise ValueError("Work order must be assigned before lock-out")

    if not lock_number or not lock_number.strip():
        raise ValueError("Lock number is required")

    work_order.lock_out_confirmed = True
    work_order.lock_number = lock_number.strip()