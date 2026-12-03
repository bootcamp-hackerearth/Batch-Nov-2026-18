from datetime import datetime, timezone

import pytest

from models import Asset, RepairRecord, WorkOrder
from workorders.lifecycle import (
    assign,
    close,
    complete,
    request_parts,
    resume,
    start,
)

DUE_BY = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)


def make_asset(energy_types=None):
    return Asset("A-001", "Zone 1", "A", energy_types or [], ["CAUSE-01"])


def make_work_order(status="new", lock_out_confirmed=False, lock_number=None):
    return WorkOrder(
        wo_id="WO-001",
        request_id="REQ-001",
        asset_id="A-001",
        status=status,
        skill_required="electrical",
        technician_id=None,
        lock_out_confirmed=lock_out_confirmed,
        lock_number=lock_number,
        due_by=DUE_BY,
    )


def make_repair_record(wo_id="WO-001", cause_code="CAUSE-01"):
    return RepairRecord(
        wo_id=wo_id,
        cause_code=cause_code,
        action_taken="Replaced bearing",
        downtime_min=30,
        root_cause_text="Bearing wear",
        closed_by="T-001",
    )


def test_assign_moves_new_work_order_to_assigned():
    work_order = assign(make_work_order(), "T-001")

    assert work_order.status == "assigned"
    assert work_order.technician_id == "T-001"


def test_assign_rejects_work_order_not_new():
    with pytest.raises(ValueError):
        assign(make_work_order("assigned"), "T-001")


def test_start_moves_assigned_work_order_to_in_progress():
    work_order = start(make_work_order("assigned"), make_asset())

    assert work_order.status == "in_progress"


def test_start_sets_started_at():
    work_order = start(make_work_order("assigned"), make_asset())

    assert work_order.started_at is not None


def test_start_requires_lockout_for_energy_asset():
    with pytest.raises(ValueError):
        start(make_work_order("assigned"), make_asset(["electrical"]))


def test_start_allows_confirmed_lockout_for_energy_asset():
    work_order = make_work_order("assigned", True, "LOCK-001")

    assert start(work_order, make_asset(["electrical"])).status == "in_progress"


def test_start_rejects_work_order_not_assigned():
    with pytest.raises(ValueError):
        start(make_work_order("new"), make_asset())


def test_request_parts_moves_in_progress_work_order_to_waiting_parts():
    work_order = request_parts(make_work_order("in_progress"))

    assert work_order.status == "waiting_parts"


def test_request_parts_rejects_work_order_not_in_progress():
    with pytest.raises(ValueError):
        request_parts(make_work_order("assigned"))


def test_resume_moves_waiting_parts_work_order_to_in_progress():
    work_order = resume(make_work_order("waiting_parts"))

    assert work_order.status == "in_progress"


def test_resume_rejects_work_order_not_waiting_parts():
    with pytest.raises(ValueError):
        resume(make_work_order("in_progress"))


def test_complete_moves_in_progress_work_order_to_completed():
    work_order = complete(make_work_order("in_progress"))

    assert work_order.status == "completed"


def test_complete_sets_completed_at():
    work_order = complete(make_work_order("in_progress"))

    assert work_order.completed_at is not None


def test_complete_rejects_work_order_not_in_progress():
    with pytest.raises(ValueError):
        complete(make_work_order("assigned"))


def test_close_completed_work_order_with_matching_repair_record():
    work_order = close(
        make_work_order("completed"),
        make_repair_record(),
        make_asset(),
    )

    assert work_order.status == "closed"


def test_close_sets_closed_at():
    work_order = close(
        make_work_order("completed"),
        make_repair_record(),
        make_asset(),
    )

    assert work_order.closed_at is not None


def test_close_without_repair_record_raises():
    with pytest.raises(ValueError):
        close(make_work_order("completed"), None, make_asset())


def test_close_with_mismatched_repair_record_raises():
    with pytest.raises(ValueError):
        close(
            make_work_order("completed"),
            make_repair_record(wo_id="WO-999"),
            make_asset(),
        )


def test_close_with_cause_code_not_on_asset_raises():
    with pytest.raises(ValueError):
        close(
            make_work_order("completed"),
            make_repair_record(cause_code="CAUSE-999"),
            make_asset(),
        )


def test_close_rejects_work_order_not_completed():
    with pytest.raises(ValueError):
        close(make_work_order("in_progress"), make_repair_record(), make_asset())
