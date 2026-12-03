from datetime import datetime, timedelta, timezone

import pytest

from intake.priority import (
    calculate_due_by,
    calculate_priority,
    update_priority,
)
from models import BreakdownRequest, WorkOrder

CREATED = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)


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
        due_by=CREATED,
    )


def test_t01_priority_matrix_safety_major():
    assert calculate_priority("major", "none", "B") == "P1"


@pytest.mark.parametrize(
    ("safety_impact", "production_impact", "criticality", "expected"),
    [
        ("major", "none", "C", "P1"),
        ("none", "line_down", "C", "P1"),
        ("minor", "none", "C", "P2"),
        ("none", "partial", "C", "P2"),
        ("none", "none", "A", "P2"),
        ("none", "none", "B", "P3"),
        ("none", "other", "B", "P4"),
    ],
)
def test_priority_matrix(
    safety_impact,
    production_impact,
    criticality,
    expected,
):
    assert (
        calculate_priority(
            safety_impact,
            production_impact,
            criticality,
        )
        == expected
    )


@pytest.mark.parametrize(
    ("priority", "delta"),
    [
        ("P1", timedelta(minutes=30)),
        ("P2", timedelta(hours=2)),
        ("P3", timedelta(hours=8)),
    ],
)
def test_due_by_targets(priority, delta):
    assert calculate_due_by(priority, CREATED) == CREATED + delta


def test_p4_due_by_uses_working_days():
    assert calculate_due_by("P4", CREATED) == datetime(
        2026,
        12,
        9,
        9,
        0,
        tzinfo=timezone.utc,
    )


def test_update_priority_before_closure():
    request = make_request()
    work_order = make_work_order()

    assert update_priority(request, "P2", work_order).priority == "P2"


def test_update_priority_without_work_order():
    assert update_priority(make_request(), "P2").priority == "P2"


def test_update_priority_after_closure_raises():
    with pytest.raises(ValueError):
        update_priority(make_request(), "P2", make_work_order("closed"))


def test_update_priority_rejects_invalid_priority():
    with pytest.raises(ValueError):
        update_priority(make_request(), "P5")
