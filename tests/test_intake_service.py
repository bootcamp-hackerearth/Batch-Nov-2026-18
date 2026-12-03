from datetime import datetime, timedelta, timezone

import pytest

from exceptions import PriorityChangeNotAllowed
from models import BreakdownRequest, WorkOrder
from services.intake import IntakeService

CREATED = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)
DUE_BY = CREATED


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


def test_create_request_returns_priority_and_created_at():
    service = IntakeService()

    request = service.create_request(
        asset_id="A-001",
        reported_by="Operator",
        symptom="Pump stopped",
        safety_impact="major",
        production_impact="none",
        criticality="C",
        request_id="REQ-001",
        created_at=CREATED,
    )

    assert isinstance(request, BreakdownRequest)
    assert request.priority == "P1"
    assert request.created_at == CREATED


def test_calculate_priority_delegates():
    service = IntakeService()

    assert service.calculate_priority("none", "line_down", "C") == "P1"


def test_calculate_due_by_delegates():
    service = IntakeService()

    assert service.calculate_due_by("P1", CREATED) == CREATED + timedelta(
        minutes=30
    )


def test_change_priority_delegates():
    service = IntakeService()
    request = BreakdownRequest(
        "A-001",
        "Operator",
        "Pump stopped",
        "none",
        "none",
        "P1",
        "REQ-001",
        CREATED,
    )

    service.change_priority(request, "P3")

    assert request.priority == "P3"


def test_change_priority_rejects_closed_work_order():
    service = IntakeService()
    request = BreakdownRequest(
        "A-001",
        "Operator",
        "Pump stopped",
        "none",
        "none",
        "P1",
        "REQ-001",
        CREATED,
    )

    with pytest.raises(PriorityChangeNotAllowed):
        service.change_priority(request, "P3", make_work_order("closed"))
