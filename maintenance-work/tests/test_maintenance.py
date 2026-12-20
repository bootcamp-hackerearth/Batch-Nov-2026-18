from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from intake.priority import calculate_priority, calculate_due_by
from intake.request import Requests
from reports.mttr import calculate_mttr, calculate_mttr_report
from reports.repeats import find_repeat_failures
from sla.monitor import check_sla
from workorders.dispatch import (
    Technician,
    dispatch_technician,
    create_technician,
)
from workorders.lifecycle import WorkOrder
from workorders.lockout import confirm_lockout
from workorders.parts import issue_part, work_order_parts_cost
from workorders.repair import RepairRecord, validate_repair_record


def test_calculate_priority():
    test_cases = [
        ("major", "none", "B", "P1"),
        ("none", "line_down", "B", "P1"),
        ("minor", "none", "B", "P2"),
        ("none", "partial", "B", "P2"),
        ("none", "none", "A", "P2"),
        ("none", "none", "B", "P3"),
        ("none", "none", "C", "P3"),
    ]

    for safety, production, criticality, expected in test_cases:
        assert calculate_priority(safety, production, criticality) == expected


def test_calculate_due_by():
    created = datetime(2026, 12, 3, 10, 0)

    assert calculate_due_by("P1", created) == created + timedelta(minutes=30)
    assert calculate_due_by("P2", created) == created + timedelta(hours=2)
    assert calculate_due_by("P3", created) == created + timedelta(hours=8)


def make_request(**changes):
    values = {
        "request_id": "REQ1",
        "asset_id": "AST1",
        "reported_by": "Operator1",
        "symptom": "Machine stopped",
        "safety_impact": "none",
        "production_impact": "none",
        "priority": "P3",
        "created_at": datetime(2026, 12, 3, 10, 0),
    }

    values.update(changes)
    return Requests(**values)


def test_valid_request():
    request = make_request()

    assert request.asset_id == "AST1"

    with pytest.raises(ValueError):
        make_request(safety_impact="invalid")


def make_technician(
    tech_id,
    skills=None,
    zone="ZONE-1",
    shift="A",
    on_call=False,
    absent=False,
):
    return Technician(
        tech_id,
        skills or ["electrical"],
        zone,
        shift,
        on_call,
        absent,
    )


def test_dispatch_p1_on_call():
    on_call = make_technician("T03", shift="B", on_call=True)

    assert dispatch_technician(
        [on_call], "electrical", "A", "ZONE-1", "P1", {}
    ) == on_call

    same_zone = make_technician("T02", zone="ZONE-1")
    other_zone = make_technician("T01", zone="ZONE-2")

    assert dispatch_technician(
        [other_zone, same_zone],
        "electrical",
        "A",
        "ZONE-1",
        "P2",
        {},
    ) == same_zone

    assert dispatch_technician(
        [], "electrical", "A", "ZONE-1", "P2", {}
    ) is None

    with pytest.raises(ValueError):
        create_technician(
            [], "T04", ["unknown"], "ZONE-1", "A", False, False
        )


def make_work_order(status="new", wo_id="WO1"):
    return WorkOrder(
        wo_id=wo_id,
        request_id="REQ1",
        asset_id="AST1",
        status=status,
        skill_required="mechanical",
        technician_id=None,
        lock_out_confirmed=False,
        lock_number=None,
        due_by=datetime(2026, 12, 3, 10, 30),
        started_at=None,
        completed_at=None,
        closed_at=None,
    )


def test_confirm_lockout():
    order = make_work_order("assigned")

    confirm_lockout(order, "LOCK-101")

    assert order.lock_out_confirmed is True
    assert order.lock_number == "LOCK-101"


def test_complete_work_order_lifecycle():
    order = make_work_order()

    order.assign("T01")
    order.lock_out_confirmed = True
    order.lock_number = "LOCK-101"
    order.start(["mechanical"])

    stock = {"MOTOR-01": 5}
    part_issues = []

    issue = issue_part(
        stock,
        part_issues,
        "WO1",
        "MOTOR-01",
        2,
        25.0,
    )

    assert issue.qty == 2
    assert stock["MOTOR-01"] == 3
    assert work_order_parts_cost(part_issues, "WO1") == 50.0

    order.request_parts()

    assert order.status == "waiting_parts"

    order.resume()
    order.complete()

    assert order.status == "completed"

    with pytest.raises(ValueError):
        issue_part(
            stock,
            part_issues,
            "WO1",
            "MOTOR-01",
            99,
            10.0,
        )


def make_repair(**changes):
    values = {
        "wo_id": "WO1",
        "cause_code": "MOTOR",
        "action_taken": "Replaced motor",
        "downtime_min": 30,
        "root_cause_text": None,
        "closed_by": "T01",
    }

    values.update(changes)
    return RepairRecord(**values)


def create_mttr_test_data():
    assets = [
        SimpleNamespace(asset_id="A001", asset_class="Motor", criticality="A"),
        SimpleNamespace(asset_id="A002", asset_class="Pump", criticality="B"),
        SimpleNamespace(asset_id="A003", asset_class="Conveyor", criticality="C"),
    ]

    work_orders = [
        SimpleNamespace(
            wo_id="WO001",
            asset_id="A001",
            status="closed",
            closed_at=datetime(2026, 12, 1),
        ),
        SimpleNamespace(
            wo_id="WO002",
            asset_id="A002",
            status="closed",
            closed_at=datetime(2026, 12, 2),
        ),
        SimpleNamespace(
            wo_id="WO003",
            asset_id="A001",
            status="closed",
            closed_at=datetime(2026, 12, 3),
        ),
        SimpleNamespace(
            wo_id="WO004",
            asset_id="A003",
            status="in_progress",
            closed_at=None,
        ),
    ]

    repair_records = [
        SimpleNamespace(wo_id="WO001", downtime_min=30),
        SimpleNamespace(wo_id="WO002", downtime_min=90),
        SimpleNamespace(wo_id="WO003", downtime_min=60),
        SimpleNamespace(wo_id="WO004", downtime_min=120),
    ]

    return work_orders, repair_records, assets


def test_valid_repair_record():
    validate_repair_record(make_repair(), ["MOTOR"], "P3")

    assert calculate_mttr([30, 90, 60]) == {
        "mttr_min": 60.0,
        "count": 3,
    }

    assert calculate_mttr([]) == {
        "mttr_min": 0,
        "count": 0,
    }

    work_orders, repairs, assets = create_mttr_test_data()

    result = calculate_mttr_report(
        work_orders,
        repairs,
        assets,
        asset_class="Motor",
    )

    assert result == {
        "mttr_min": 45.0,
        "count": 2,
    }

    with pytest.raises(ValueError):
        calculate_mttr_report(
            work_orders,
            repairs,
            assets,
            from_date=datetime(2026, 12, 3),
            to_date=datetime(2026, 12, 1),
        )


def test_repeat_failure_within_30_days():
    now = datetime(2026, 12, 3, 10, 0)

    orders = [
        SimpleNamespace(
            wo_id="WO1",
            request_id="REQ1",
            asset_id="AST1",
            status="closed",
        ),
        SimpleNamespace(
            wo_id="WO2",
            request_id="REQ2",
            asset_id="AST1",
            status="closed",
        ),
    ]

    repairs = [
        SimpleNamespace(wo_id="WO1", cause_code="MOTOR"),
        SimpleNamespace(wo_id="WO2", cause_code="MOTOR"),
    ]

    requests = [
        SimpleNamespace(
            request_id="REQ1",
            created_at=now - timedelta(days=20),
        ),
        SimpleNamespace(
            request_id="REQ2",
            created_at=now,
        ),
    ]

    result = find_repeat_failures(orders, repairs, requests)

    assert result == [
        {
            "asset_id": "AST1",
            "cause_code": "MOTOR",
            "wo_ids": ["WO1", "WO2"],
        }
    ]

    p1_order = SimpleNamespace(
        wo_id="WO-P1",
        due_by=now,
        started_at=None,
    )

    p1_request = SimpleNamespace(priority="P1")

    notification = check_sla(p1_order, p1_request, now)
    assert notification is not None
    assert "P1 work order WO-P1" in notification

    p1_order.started_at = now

    assert check_sla(p1_order, p1_request, now) is None

    assert check_sla(
        p1_order,
        SimpleNamespace(priority="P3"),
        now,
    ) is None


def test_repeat_failure_outside_30_days():
    orders = [
        SimpleNamespace(
            wo_id="WO1",
            request_id="REQ1",
            asset_id="AST1",
            status="closed",
        ),
        SimpleNamespace(
            wo_id="WO2",
            request_id="REQ2",
            asset_id="AST1",
            status="closed",
        ),
    ]

    repairs = [
        SimpleNamespace(wo_id="WO1", cause_code="MOTOR"),
        SimpleNamespace(wo_id="WO2", cause_code="MOTOR"),
    ]

    requests = [
        SimpleNamespace(
            request_id="REQ1",
            created_at=datetime(2026, 11, 2),
        ),
        SimpleNamespace(
            request_id="REQ2",
            created_at=datetime(2026, 12, 3),
        ),
    ]

    result = find_repeat_failures(orders, repairs, requests)

    assert result == []


def test_repeat_failure_exactly_30_days():
    orders = [
        SimpleNamespace(
            wo_id="WO1",
            request_id="REQ1",
            asset_id="AST1",
            status="closed",
        ),
        SimpleNamespace(
            wo_id="WO2",
            request_id="REQ2",
            asset_id="AST1",
            status="closed",
        ),
    ]

    repairs = [
        SimpleNamespace(wo_id="WO1", cause_code="MOTOR"),
        SimpleNamespace(wo_id="WO2", cause_code="MOTOR"),
    ]

    requests = [
        SimpleNamespace(
            request_id="REQ1",
            created_at=datetime(2026, 11, 3),
        ),
        SimpleNamespace(
            request_id="REQ2",
            created_at=datetime(2026, 12, 3),
        ),
    ]

    result = find_repeat_failures(orders, repairs, requests)

    assert len(result) == 1
    assert result[0]["wo_ids"] == ["WO1", "WO2"]


def test_repeat_failure_different_assets():
    orders = [
        SimpleNamespace(
            wo_id="WO1",
            request_id="REQ1",
            asset_id="AST1",
            status="closed",
        ),
        SimpleNamespace(
            wo_id="WO2",
            request_id="REQ2",
            asset_id="AST2",
            status="closed",
        ),
    ]

    repairs = [
        SimpleNamespace(wo_id="WO1", cause_code="MOTOR"),
        SimpleNamespace(wo_id="WO2", cause_code="MOTOR"),
    ]

    requests = [
        SimpleNamespace(
            request_id="REQ1",
            created_at=datetime(2026, 12, 1),
        ),
        SimpleNamespace(
            request_id="REQ2",
            created_at=datetime(2026, 12, 2),
        ),
    ]

    result = find_repeat_failures(orders, repairs, requests)

    assert result == []


def test_repeat_failure_different_cause_codes():
    orders = [
        SimpleNamespace(
            wo_id="WO1",
            request_id="REQ1",
            asset_id="AST1",
            status="closed",
        ),
        SimpleNamespace(
            wo_id="WO2",
            request_id="REQ2",
            asset_id="AST1",
            status="closed",
        ),
    ]

    repairs = [
        SimpleNamespace(wo_id="WO1", cause_code="MOTOR"),
        SimpleNamespace(wo_id="WO2", cause_code="BEARING"),
    ]

    requests = [
        SimpleNamespace(
            request_id="REQ1",
            created_at=datetime(2026, 12, 1),
        ),
        SimpleNamespace(
            request_id="REQ2",
            created_at=datetime(2026, 12, 2),
        ),
    ]

    result = find_repeat_failures(orders, repairs, requests)

    assert result == []


def test_repeat_failure_exactly_30_days_plus_one_hour():
    """Exactly 30 days + 1 hour should NOT be a repeat failure."""
    orders = [
        SimpleNamespace(
            wo_id="WO1",
            request_id="REQ1",
            asset_id="AST1",
            status="closed",
        ),
        SimpleNamespace(
            wo_id="WO2",
            request_id="REQ2",
            asset_id="AST1",
            status="closed",
        ),
    ]

    repairs = [
        SimpleNamespace(wo_id="WO1", cause_code="MOTOR"),
        SimpleNamespace(wo_id="WO2", cause_code="MOTOR"),
    ]

    requests = [
        SimpleNamespace(
            request_id="REQ1",
            created_at=datetime(2026, 11, 3, 10, 0),
        ),
        SimpleNamespace(
            request_id="REQ2",
            created_at=datetime(2026, 12, 3, 11, 0),  # 30 days + 1 hour later
        ),
    ]

    result = find_repeat_failures(orders, repairs, requests)

    assert result == []