from exceptions import LockoutRequiredError

LOCKOUT_ENERGY_TYPES = {"electrical", "mechanical", "hydraulic"}


def confirm_lockout(work_order, lock_number):
    if not lock_number:
        raise LockoutRequiredError("lock_number is required")

    work_order.lock_out_confirmed = True
    work_order.lock_number = lock_number
    return work_order


def validate_lockout(asset, work_order):
    if not LOCKOUT_ENERGY_TYPES.intersection(asset.energy_types):
        return

    if not work_order.lock_out_confirmed or not work_order.lock_number:
        raise LockoutRequiredError(
            "lock-out confirmation and lock number are required"
        )
