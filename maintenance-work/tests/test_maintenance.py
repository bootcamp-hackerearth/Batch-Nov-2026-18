import sys
from pathlib import Path
from datetime import datetime, timedelta
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest

from intake.priority import calculate_priority, calculate_due_by
from intake.request import Requests
from reports.mttr import calculate_mttr, calculate_mttr_report
from reports.repeats import find_repeat_failures
from sla.monitor import check_sla
from workorders.dispatch import Technician, dispatch_technician
from workorders.lifecycle import WorkOrder
from workorders.lockout import confirm_lockout
from workorders.repair import RepairRecord, validate_repair_record


# ---------- Priority tests ----------

@pytest.mark.parametrize(
    "safety, production, criticality, expected",
    [
        ("major", "none", "B", "P1"),
        ("none", "line_down", "B", "P1"),
        ("minor", "none", "B", "P2"),
        ("none", "partial", "B", "P2"),
        ("none", "none", "A", "P2"),
        ("none", "none", "B", "P3"),
        ("none", "none", "C", "P3"),
    ]
)
def test_calculate_priority(safety, production, criticality, expected):
    assert calculate_priority(safety, production, criticality) == expected


def test_calculate_due_by():
    created = datetime(2026, 12, 3, 10, 0)

    assert calculate_due_by("P1", created) == created + timedelta(minutes=30)
    assert calculate_due_by("P2", created) == created + timedelta(hours=2)
    assert calculate_due_by("P3", created) == created + timedelta(hours=8)


def test_p4_due_by_three_working_days():
    created = datetime(2026, 12, 4, 10, 0)
    expected = datetime(2026, 12, 9, 10, 0)

    assert calculate_due_by("P4", created) == expected


def test_invalid_priority():
    with pytest.raises(ValueError):
        calculate_due_by("P5", datetime.now())


# ---------- Breakdown request tests ----------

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


def test_request_symptom_over_500_characters():
    with pytest.raises(ValueError):
        make_request(symptom="A" * 501)


def test_invalid_safety_impact():
    with pytest.raises(ValueError):
        make_request(safety_impact="high")


def test_invalid_production_impact():
    with pytest.raises(ValueError):
        make_request(production_impact="full")


# ---------- Dispatch tests ----------

def make_technician(tech_id, skills=None, zone="Z1",
                    shift="A", on_call=False, absent=False):
    return Technician(
        tech_id,
        skills or ["electrical"],
        zone,
        shift,
        on_call,
        absent
    )


def test_dispatch_fewest_open_work_orders():
    technicians = [
        make_technician("T01"),
        make_technician("T02")
    ]

    result = dispatch_technician(
        technicians, "electrical", "A", "Z1", "P2",
        {"T01": 3, "T02": 1}
    )

    assert result.tech_id == "T02"


def test_dispatch_p1_on_call():
    technician = make_technician(
        "T03", shift="B", on_call=True
    )

    result = dispatch_technician(
        [technician], "electrical", "A", "Z1", "P1", {}
    )

    assert result.tech_id == "T03"


def test_dispatch_rejects_wrong_skill():
    technician = make_technician("T04", skills=["mechanical"])

    result = dispatch_technician(
        [technician], "electrical", "A", "Z1", "P2", {}
    )

    assert result is None


def test_dispatch_rejects_absent_technician():
    technician = make_technician("T05", absent=True)

    result = dispatch_technician(
        [technician], "electrical", "A", "Z1", "P2", {}
    )

    assert result is None


def test_dispatch_tie_uses_lowest_technician_id():
    technicians = [
        make_technician("T02"),
        make_technician("T01")
    ]

    result = dispatch_technician(
        technicians, "electrical", "A", "Z1", "P2", {}
    )

    assert result.tech_id == "T01"


# ---------- Work order and LOTO tests ----------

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
        closed_at=None
    )


def test_assign_work_order():
    order = make_work_order()
    order.assign("T01")

    assert order.status == "assigned"
    assert order.technician_id == "T01"


def test_start_requires_lockout_for_mechanical_asset():
    order = make_work_order("assigned")

    with pytest.raises(ValueError):
        order.start(["mechanical"])


def test_confirm_lockout():
    order = make_work_order("assigned")
    confirm_lockout(order, "LOCK-101")

    assert order.lock_out_confirmed is True
    assert order.lock_number == "LOCK-101"


def test_lockout_rejects_empty_lock_number():
    order = make_work_order("assigned")

    with pytest.raises(ValueError):
        confirm_lockout(order, " ")


def test_start_after_lockout():
    order = make_work_order("assigned")
    confirm_lockout(order, "LOCK-101")
    order.start(["mechanical"])

    assert order.status == "in_progress"
    assert order.started_at is not None


def test_start_without_loto_for_instrumentation():
    order = make_work_order("assigned")
    order.start(["instrumentation"])

    assert order.status == "in_progress"


def test_complete_work_order_lifecycle():
    order = make_work_order()
    order.assign("T01")
    order.confirmed = True
    order.lock_out_confirmed = True
    order.lock_number = "LOCK-101"
    order.start(["mechanical"])
    order.request_parts()
    order.resume()
    order.complete()

    assert order.status == "completed"


# ---------- Repair record tests ----------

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


def test_valid_repair_record():
    validate_repair_record(make_repair(), ["MOTOR"], "P3")


def test_repair_rejects_invalid_cause():
    with pytest.raises(ValueError):
        validate_repair_record(
            make_repair(cause_code="WRONG"), ["MOTOR"], "P3"
        )


def test_repair_rejects_empty_action():
    with pytest.raises(ValueError):
        validate_repair_record(
            make_repair(action_taken=" "), ["MOTOR"], "P3"
        )


@pytest.mark.parametrize("downtime", [-1, 2.5, True])
def test_repair_rejects_invalid_downtime(downtime):
    with pytest.raises(ValueError):
        validate_repair_record(
            make_repair(downtime_min=downtime), ["MOTOR"], "P3"
        )


def test_repair_requires_root_cause_for_p1():
    with pytest.raises(ValueError):
        validate_repair_record(make_repair(), ["MOTOR"], "P1")


def test_close_requires_repair_record():
    order = make_work_order("completed")

    with pytest.raises(ValueError):
        order.close(None, ["MOTOR"], "P3")


def test_close_with_valid_repair_record():
    order = make_work_order("completed")
    order.close(make_repair(), ["MOTOR"], "P3")

    assert order.status == "closed"


# ---------- MTTR tests ----------

def test_calculate_mttr():
    result = calculate_mttr([30, 90, 60])

    assert result == {"mttr_min": 60.0, "count": 3}


def test_calculate_mttr_empty_list():
    result = calculate_mttr([])

    assert result == {"mttr_min": 0, "count": 0}


# ---------- Repeat failure tests ----------

def test_repeat_failure_within_30_days():
    now = datetime(2026, 12, 3, 10, 0)

    orders = [
        SimpleNamespace(
            wo_id="WO1", request_id="REQ1",
            asset_id="AST1", status="closed"
        ),
        SimpleNamespace(
            wo_id="WO2", request_id="REQ2",
            asset_id="AST1", status="closed"
        )
    ]

    repairs = [
        SimpleNamespace(wo_id="WO1", cause_code="MOTOR"),
        SimpleNamespace(wo_id="WO2", cause_code="MOTOR")
    ]

    requests = [
        SimpleNamespace(
            request_id="REQ1", created_at=now - timedelta(days=20)
        ),
        SimpleNamespace(request_id="REQ2", created_at=now)
    ]

    result = find_repeat_failures(orders, repairs, requests)

    assert result == [{
        "asset_id": "AST1",
        "cause_code": "MOTOR",
        "wo_ids": ["WO1", "WO2"]
    }]


def test_repeat_failure_outside_30_days():
    now = datetime(2026, 12, 3, 10, 0)

    orders = [
        SimpleNamespace(
            wo_id="WO1", request_id="REQ1",
            asset_id="AST1", status="closed"
        ),
        SimpleNamespace(
            wo_id="WO2", request_id="REQ2",
            asset_id="AST1", status="closed"
        )
    ]

    repairs = [
        SimpleNamespace(wo_id="WO1", cause_code="MOTOR"),
        SimpleNamespace(wo_id="WO2", cause_code="MOTOR")
    ]

    requests = [
        SimpleNamespace(
            request_id="REQ1", created_at=now - timedelta(days=31)
        ),
        SimpleNamespace(request_id="REQ2", created_at=now)
    ]

    assert find_repeat_failures(orders, repairs, requests) == []


# ---------- SLA tests ----------

def test_p1_sla_notification_after_30_minutes():
    order = make_work_order("assigned")
    request = make_request(priority="P1")

    result = check_sla(
        order, request, order.due_by + timedelta(minutes=1)
    )

    assert result is not None
    assert "maintenance supervisor" in result


def test_p1_sla_no_notification_before_deadline():
    order = make_work_order("assigned")
    request = make_request(priority="P1")

    result = check_sla(
        order, request, order.due_by - timedelta(minutes=1)
    )

    assert result is None


def test_sla_no_notification_if_already_started():
    order = make_work_order("in_progress")
    order.started_at = datetime.now()
    request = make_request(priority="P1")

    assert check_sla(order, request, order.due_by) is None


def test_sla_does_not_notify_p3():
    order = make_work_order("assigned")
    request = make_request(priority="P3")

    assert check_sla(order, request, order.due_by) is None



def test_p2_sla_notification_after_2_hours():
    order = make_work_order("assigned")
    request = make_request(priority="P2")

    result = check_sla(
        order, request, order.due_by + timedelta(minutes=1)
    )

    assert result is not None
    assert "P2" in result
    assert "2 hours" in result
    assert "maintenance supervisor" in result


def test_p2_sla_no_notification_before_deadline():
    order = make_work_order("assigned")
    request = make_request(priority="P2")

    result = check_sla(
        order, request, order.due_by - timedelta(minutes=1)
    )

    assert result is None


# ---------- MTTR report filter tests ----------

def create_mttr_test_data():

    assets = [
        SimpleNamespace(asset_id="A001", criticality="A"),
        SimpleNamespace(asset_id="A002", criticality="B"),
        SimpleNamespace(asset_id="A003", criticality="C")
    ]

    work_orders = [
        SimpleNamespace(
            wo_id="WO001",
            asset_id="A001",
            status="closed",
            closed_at=datetime(2026, 12, 1)
        ),
        SimpleNamespace(
            wo_id="WO002",
            asset_id="A002",
            status="closed",
            closed_at=datetime(2026, 12, 2)
        ),
        SimpleNamespace(
            wo_id="WO003",
            asset_id="A001",
            status="closed",
            closed_at=datetime(2026, 12, 3)
        ),
        SimpleNamespace(
            wo_id="WO004",
            asset_id="A003",
            status="in_progress",
            closed_at=None
        )
    ]

    repair_records = [
        SimpleNamespace(wo_id="WO001", downtime_min=30),
        SimpleNamespace(wo_id="WO002", downtime_min=90),
        SimpleNamespace(wo_id="WO003", downtime_min=60),
        SimpleNamespace(wo_id="WO004", downtime_min=120)
    ]

    return work_orders, repair_records, assets


def test_mttr_report_without_filters():

    work_orders, repair_records, assets = create_mttr_test_data()

    result = calculate_mttr_report(
        work_orders, repair_records, assets
    )

    assert result == {"mttr_min": 60.0, "count": 3}


def test_mttr_report_asset_class_filter():

    work_orders, repair_records, assets = create_mttr_test_data()

    result = calculate_mttr_report(
        work_orders,
        repair_records,
        assets,
        asset_class="A"
    )

    assert result == {"mttr_min": 45.0, "count": 2}


def test_mttr_report_date_filter():

    work_orders, repair_records, assets = create_mttr_test_data()

    result = calculate_mttr_report(
        work_orders,
        repair_records,
        assets,
        from_date=datetime(2026, 12, 2).date(),
        to_date=datetime(2026, 12, 3).date()
    )

    assert result == {"mttr_min": 75.0, "count": 2}


def test_mttr_report_combined_filters():

    work_orders, repair_records, assets = create_mttr_test_data()

    result = calculate_mttr_report(
        work_orders,
        repair_records,
        assets,
        asset_class="A",
        from_date=datetime(2026, 12, 2).date(),
        to_date=datetime(2026, 12, 3).date()
    )

    assert result == {"mttr_min": 60.0, "count": 1}


def test_mttr_report_empty_result():

    work_orders, repair_records, assets = create_mttr_test_data()

    result = calculate_mttr_report(
        work_orders,
        repair_records,
        assets,
        asset_class="C"
    )

    assert result == {"mttr_min": 0, "count": 0}


def test_mttr_report_invalid_date_range():

    work_orders, repair_records, assets = create_mttr_test_data()

    with pytest.raises(ValueError):
        calculate_mttr_report(
            work_orders,
            repair_records,
            assets,
            from_date=datetime(2026, 12, 5).date(),
            to_date=datetime(2026, 12, 1).date()
        )

def test_dispatch_prefers_same_zone():
    technicians = [
        make_technician("T01", zone="Z1"),
        make_technician("T02", zone="Z2")
    ]

    result = dispatch_technician(
        technicians,
        "electrical",
        "A",
        "Z1",
        "P2",
        {"T01": 3, "T02": 0}
    )

    assert result.tech_id == "T01"


def test_dispatch_uses_other_zone_when_same_zone_unavailable():
    technicians = [
        make_technician("T01", zone="Z2"),
        make_technician("T02", zone="Z3")
    ]

    result = dispatch_technician(
        technicians,
        "electrical",
        "A",
        "Z1",
        "P2",
        {"T01": 3, "T02": 1}
    )

    assert result.tech_id == "T02"


def test_dispatch_returns_none_when_no_candidates():
    technicians = [
        make_technician(
            "T01",
            skills=["mechanical"],
            zone="Z2"
        )
    ]

    result = dispatch_technician(
        technicians,
        "electrical",
        "A",
        "Z1",
        "P2",
        {}
    )

    assert result is None