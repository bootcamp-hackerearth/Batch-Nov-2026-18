from exceptions import InvalidTransitionError, LockoutRequiredError

LOCKOUT_STATUSES = {"new", "assigned"}


def confirm_lockout(work_order, lock_number):
    if work_order.status not in LOCKOUT_STATUSES:
        raise InvalidTransitionError(
            f"cannot confirm lock-out from status {work_order.status}"
        )

    if not lock_number:
        raise LockoutRequiredError("lock_number is required")

    work_order.lock_out_confirmed = True
    work_order.lock_number = lock_number
    return work_order


def validate_lockout(asset, work_order):
    if not asset.requires_lockout():
        return

    if not work_order.lock_out_confirmed or not work_order.lock_number:
        raise LockoutRequiredError(
            "lock-out confirmation and lock number are required"
        )
