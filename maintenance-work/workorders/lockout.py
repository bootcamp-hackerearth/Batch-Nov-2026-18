# workorders/lockout.py: Enforces LOTO (Lockout-Tagout) safety verification before starting work.
from datetime import datetime, timezone

from errors import LockoutRequiredError
from workorders.lifecycle import check_matching_asset, transition_status

ENERGY_ISOLATION_TYPES = {'electrical', 'mechanical', 'hydraulic'}


def requires_lockout(asset):
    """Return True if the asset has electrical, mechanical, or hydraulic energy (R-04)."""
    for energy in asset.energy_types:
        if energy in ENERGY_ISOLATION_TYPES:
            return True
    return False


def start_work(work_order, asset, lock_out_confirmed, lock_number=None, now=None):
    """Start work only after Lock-Out Tag-Out is confirmed for energy assets (F-05, R-04)."""
    check_matching_asset(work_order, asset, 'R-04')

    if lock_number:
        clean_lock = lock_number.strip()
    else:
        clean_lock = ''

    if requires_lockout(asset) and (not lock_out_confirmed or not clean_lock):
        raise LockoutRequiredError(
            f'lock-out confirmation and lock_number required for asset {asset.asset_id}',
            rule_id='R-04',
        )

    transition_status(work_order, 'in_progress')
    work_order.lock_out_confirmed = lock_out_confirmed
    if clean_lock:
        work_order.lock_number = clean_lock
    else:
        work_order.lock_number = None

    if work_order.started_at is None:
        if now is not None:
            work_order.started_at = now
        else:
            work_order.started_at = datetime.now(timezone.utc)
    return work_order
