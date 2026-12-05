# workorders/lockout.py: Enforces LOTO (Lockout-Tagout) safety verification before starting work.
# Requires explicit lockout_verified=True for high/critical criticality assets.
from datetime import datetime, timezone

from errors import LockoutRequiredError
from workorders.lifecycle import require_matching_asset, transition_status

ENERGY_ISOLATION_TYPES = {'electrical', 'mechanical', 'hydraulic'}


def requires_lockout(asset):
    """Return True if the asset has electrical, mechanical, or hydraulic energy (R-04)."""
    for energy in asset.energy_types:
        if energy in ENERGY_ISOLATION_TYPES:
            return True
    return False


@require_matching_asset('R-04')
def start_work(work_order, asset, lock_out_confirmed, lock_number=None, now=None):
    """Start work only after Lock-Out Tag-Out is confirmed for energy assets (F-05, R-04)."""
    clean_lock = lock_number.strip() if lock_number else ''

    if requires_lockout(asset) and (not lock_out_confirmed or not clean_lock):
        raise LockoutRequiredError(
            f'lock-out confirmation and lock_number required for asset {asset.asset_id}',
            rule_id='R-04',
        )

    transition_status(work_order, 'in_progress')
    work_order.lock_out_confirmed = lock_out_confirmed
    work_order.lock_number = clean_lock or None
    if work_order.started_at is None:
        work_order.started_at = now or datetime.now(timezone.utc)
    return work_order

# End of workorders/lockout.py: Returns updated WorkOrder in_progress from start_work().
