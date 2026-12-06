from datetime import datetime, timezone

import pytest

from exceptions import InvalidTransitionError
from models import Asset, WorkOrder
from workorders.lifecycle import start
from workorders.lockout import confirm_lockout, validate_lockout

DUE_BY = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)


def make_asset(energy_types=None):
    return Asset("A-001", "Zone 1", "A", energy_types or [], ["CAUSE-01"])


def make_work_order(
    status="assigned",
    lock_out_confirmed=False,
    lock_number=None,
):
    return WorkOrder(
        wo_id="WO-001",
        request_id="REQ-001",
        asset_id="A-001",
        status=status,
        skill_required="electrical",
        technician_id="T-001",
        lock_out_confirmed=lock_out_confirmed,
        lock_number=lock_number,
        due_by=DUE_BY,
    )


def test_confirm_lockout_records_confirmation():
    work_order = confirm_lockout(make_work_order(), "LOCK-001")

    assert work_order.lock_out_confirmed is True
    assert work_order.lock_number == "LOCK-001"


@pytest.mark.parametrize("lock_number", ["", None])
def test_confirm_lockout_requires_lock_number(lock_number):
    with pytest.raises(ValueError):
        confirm_lockout(make_work_order(), lock_number)


def test_confirm_lockout_allows_new_work_order():
    work_order = confirm_lockout(
        make_work_order(status="new"),
        "LOCK-001",
    )

    assert work_order.lock_out_confirmed is True
    assert work_order.lock_number == "LOCK-001"


@pytest.mark.parametrize(
    "status",
    ["in_progress", "waiting_parts", "completed", "closed"],
)
def test_confirm_lockout_rejects_started_or_finished_work_order(status):
    work_order = make_work_order(
        status=status,
        lock_out_confirmed=True,
        lock_number="LOCK-001",
    )

    with pytest.raises(InvalidTransitionError):
        confirm_lockout(work_order, "LOCK-002")

    assert work_order.lock_number == "LOCK-001"


def test_t03_validate_lockout_rejects_unconfirmed_energy_asset():
    with pytest.raises(ValueError):
        validate_lockout(make_asset(["electrical"]), make_work_order())


def test_validate_lockout_accepts_confirmed_energy_asset():
    work_order = make_work_order(lock_out_confirmed=True, lock_number="LOCK-001")

    assert validate_lockout(make_asset(["electrical"]), work_order) is None


def test_validate_lockout_skips_asset_without_energy_types():
    assert validate_lockout(make_asset(), make_work_order()) is None


def test_t03_start_blocked_until_lockout_confirmed():
    work_order = make_work_order()
    asset = make_asset(["mechanical"])

    with pytest.raises(ValueError):
        start(work_order, asset)

    confirm_lockout(work_order, "LOCK-001")

    assert start(work_order, asset).status == "in_progress"
