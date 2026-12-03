from datetime import datetime, timezone

import pytest

from exceptions import (
    MaintenanceError,
    PriorityChangeNotAllowed,
    ResponseTargetError,
)
from intake.priority import calculate_due_by, update_priority
from models import BreakdownRequest, WorkOrder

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


def test_business_exceptions_are_value_errors():
    assert issubclass(MaintenanceError, ValueError)
    assert issubclass(PriorityChangeNotAllowed, MaintenanceError)
    assert issubclass(ResponseTargetError, MaintenanceError)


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
