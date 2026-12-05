from datetime import datetime, timezone

from errors import LockoutRequiredError
from models import Asset
from workorders.lifecycle import require_matching_asset, transition_status

ENERGY_ISOLATION_TYPES = {"electrical", "mechanical", "hydraulic"}


def requires_lockout(asset):
    """Return True if the asset has electrical, mechanical, or hydraulic energy (R-04)."""
    return any(energy in ENERGY_ISOLATION_TYPES for energy in asset.energy_types)


def _validate_loto(asset, lock_out_confirmed, clean_lock):
    """Ensure LOTO confirmation and lock number are present when isolation applies."""
    if not requires_lockout(asset):
        return
    if not lock_out_confirmed or not clean_lock:
        raise LockoutRequiredError(
            f"lock-out confirmation and lock_number required for asset {asset.asset_id}",
            rule_id="R-04",
        )


@require_matching_asset("R-04")
def start_work(
    work_order,
    asset,
    lock_out_confirmed=None,
    lock_number=None,
    now=None,
):
    """Start work only after Lock-Out Tag-Out is confirmed for energy assets (F-05, R-04)."""
    confirmed = (
        work_order.lock_out_confirmed
        if lock_out_confirmed is None
        else bool(lock_out_confirmed)
    )
    raw_lock = work_order.lock_number if lock_number is None else lock_number
    clean_lock = raw_lock.strip() if raw_lock else ""

    _validate_loto(asset, confirmed, clean_lock)

    transition_status(work_order, "in_progress")
    work_order.lock_out_confirmed = confirmed
    work_order.lock_number = clean_lock or None
    if work_order.started_at is None:
        work_order.started_at = now if now is not None else datetime.now(timezone.utc)
    return work_order


def confirm_lockout(work_order, asset_or_lock, lock_number=None, confirmed=True):
    """Record or validate LOTO isolation details on a work order."""
    if isinstance(asset_or_lock, str) and lock_number is None:
        asset = Asset(
            asset_id=work_order.asset_id,
            zone="Zone-A",
            criticality="B",
            energy_types=["electrical"],
            cause_codes=[],
        )
        raw_lock = asset_or_lock
    else:
        asset = asset_or_lock
        raw_lock = lock_number

    clean_lock = raw_lock.strip() if raw_lock else ""
    _validate_loto(asset, confirmed, clean_lock)
    work_order.lock_out_confirmed = confirmed
    work_order.lock_number = clean_lock or None
    return work_order


start_work_order_safely = start_work