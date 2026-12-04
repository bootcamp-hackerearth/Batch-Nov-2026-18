from datetime import datetime, timezone

import pytest

from exceptions import (
    InvalidTransitionError,
    LockoutRequiredError,
    MaintenanceError,
    NoTechnicianError,
    PartStockError,
    PriorityChangeNotAllowed,
    RepairRecordError,
    ResponseTargetError,
    ValidationError,
)
from intake.priority import calculate_due_by, update_priority
from models import Asset, BreakdownRequest, PartIssue, WorkOrder
from workorders.lifecycle import assign, close
from workorders.lockout import confirm_lockout, validate_lockout
from workorders.parts import consume_parts
from workorders.repair import close_work_order

CREATED = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)
DUE_BY = CREATED


def make_request(priority="P1"):
    return BreakdownRequest(
        asset_id="A-001",
        reported_by="Operator",
        symptom="Pump stopped",
        safety_impact="none",
        production_impact="none",
        priority=priority,
        request_id="REQ-001",
        created_at=CREATED,
    )


def make_work_order(status="assigned"):
    return WorkOrder(
        wo_id="WO-001",
        request_id="REQ-001",
        asset_id="A-001",
        status=status,
        skill_required="electrical",
        technician_id="T-001",
        lock_out_confirmed=False,
        lock_number=None,
        due_by=DUE_BY,
    )


def make_asset(energy_types=None):
    return Asset("A-001", "Zone 1", "A", energy_types or [], ["CAUSE-01"])


def test_business_exceptions_are_value_errors():
    for exception in (
        MaintenanceError,
        ValidationError,
        InvalidTransitionError,
        NoTechnicianError,
        LockoutRequiredError,
        RepairRecordError,
        PartStockError,
        PriorityChangeNotAllowed,
        ResponseTargetError,
    ):
        assert issubclass(exception, MaintenanceError)
        assert issubclass(exception, ValueError)


def test_r01_priority_change_after_closure_raises_specific_error():
    with pytest.raises(PriorityChangeNotAllowed):
        update_priority(make_request(), "P2", make_work_order("closed"))


def test_priority_change_before_closure_still_works():
    request = update_priority(make_request(), "P2", make_work_order())

    assert request.priority == "P2"


def test_r02_unknown_priority_due_by_raises_specific_error():
    with pytest.raises(ResponseTargetError):
        calculate_due_by("P5", CREATED)


def test_r02_unknown_priority_change_raises_specific_error():
    with pytest.raises(ResponseTargetError):
        update_priority(make_request(), "P5")


def test_validation_error_for_model_validation():
    with pytest.raises(ValidationError):
        Asset("A-001", "Zone 1", "D", [], ["CAUSE-01"])


def test_invalid_transition_error_for_wrong_status():
    with pytest.raises(InvalidTransitionError):
        assign(make_work_order("assigned"), "T-002")


def test_lockout_required_error_for_missing_confirmation():
    with pytest.raises(LockoutRequiredError):
        validate_lockout(make_asset(["electrical"]), make_work_order())


def test_lockout_required_error_for_missing_lock_number():
    with pytest.raises(LockoutRequiredError):
        confirm_lockout(make_work_order(), None)


def test_repair_record_error_for_missing_record():
    with pytest.raises(RepairRecordError):
        close(make_work_order("completed"), None, make_asset())


def test_repair_record_error_for_unknown_cause_code():
    with pytest.raises(RepairRecordError):
        close_work_order(
            work_order=make_work_order("completed"),
            asset=make_asset(),
            priority="P3",
            cause_code="CAUSE-999",
            action_taken="Fixed",
            downtime_min=10,
            root_cause_text=None,
            closed_by="T-001",
            parts_used=[],
            stock={},
        )


def test_part_stock_error_for_insufficient_stock():
    part = PartIssue(1, "WO-001", "PART-001", 2, 10.0)

    with pytest.raises(PartStockError):
        consume_parts({"PART-001": 1}, [part])
