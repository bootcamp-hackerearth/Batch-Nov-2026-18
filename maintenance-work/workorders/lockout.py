from datetime import datetime, timezone

from errors import LockoutRequiredError
from models import Asset, WorkOrder
from workorders.lifecycle import transition_status

ENERGY_ISOLATION_TYPES = {'electrical', 'mechanical', 'hydraulic'}


def requires_lockout(asset: Asset) -> bool:
    """Return True if the asset has electrical, mechanical, or hydraulic energy (R-04)."""
    return any(energy in ENERGY_ISOLATION_TYPES for energy in asset.energy_types)


def start_work(
    work_order: WorkOrder,
    asset: Asset,
    lock_out_confirmed: bool,
    lock_number: str | None = None,
    now: datetime | None = None,
) -> WorkOrder:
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
    work_order.started_at = now or datetime.now(timezone.utc)
    return work_order
