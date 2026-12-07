def confirm_lockout(work_order, lock_number):

    if work_order.status != "assigned":
        raise ValueError("Work order must be assigned before lock-out")

    if not lock_number or not lock_number.strip():
        raise ValueError("Lock number is required")

    work_order.lock_out_confirmed = True
    work_order.lock_number = lock_number.strip()

def get_work_orders_requiring_lockout(work_orders, assets):
    """Return assigned work orders that still need lock-out confirmation."""
    lockout_energy_types = {"electrical", "mechanical", "hydraulic"}
    available = []

    for work_order in work_orders:
        if work_order.status.lower() != "assigned" or work_order.lock_out_confirmed:
            continue

        asset = next(
            (item for item in assets
             if item.asset_id.upper() == work_order.asset_id.upper()),
            None,
        )
        if asset and set(asset.energy_types) & lockout_energy_types:
            available.append(work_order)

    return available


def confirm_work_order_lockout(work_order, lock_number):
    """Apply lock-out confirmation to a selected work order."""
    confirm_lockout(work_order, lock_number)
    return work_order
