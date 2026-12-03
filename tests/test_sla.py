from datetime import datetime, timedelta, timezone

from models import BreakdownRequest, WorkOrder
from sla.monitor import monitor_sla

CREATED = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)
DUE_BY = CREATED + timedelta(hours=8)


def make_request(request_id="REQ-001", priority="P1"):
    return BreakdownRequest(
        asset_id="A-001",
        reported_by="Operator",
        symptom="Pump stopped",
        safety_impact="none",
        production_impact="none",
        priority=priority,
        request_id=request_id,
        created_at=CREATED,
    )


def make_work_order(
    wo_id="WO-001",
    request_id="REQ-001",
    status="assigned",
    started_at=None,
):
    return WorkOrder(
        wo_id=wo_id,
        request_id=request_id,
        asset_id="A-001",
        status=status,
        skill_required="electrical",
        technician_id="T-001",
        lock_out_confirmed=False,
        lock_number=None,
        due_by=DUE_BY,
        started_at=started_at,
    )


def test_t07_p1_within_response_target_has_no_notification():
    notifications = monitor_sla(
        [make_work_order()],
        [make_request()],
        now=CREATED + timedelta(minutes=29),
    )

    assert notifications == []


def test_t07_p1_not_started_at_target_raises_level_one():
    notifications = monitor_sla(
        [make_work_order()],
        [make_request()],
        now=CREATED + timedelta(minutes=30),
    )

    assert len(notifications) == 1
    assert notifications[0]["wo_id"] == "WO-001"
    assert notifications[0]["priority"] == "P1"
    assert notifications[0]["level"] == 1


def test_p1_not_started_at_p2_target_raises_level_two():
    notifications = monitor_sla(
        [make_work_order()],
        [make_request()],
        now=CREATED + timedelta(hours=2),
    )

    assert len(notifications) == 1
    assert notifications[0]["level"] == 2


def test_t07_p2_not_started_at_target_raises_level_one():
    notifications = monitor_sla(
        [make_work_order()],
        [make_request(priority="P2")],
        now=CREATED + timedelta(hours=2),
    )

    assert len(notifications) == 1
    assert notifications[0]["priority"] == "P2"
    assert notifications[0]["level"] == 1


def test_p2_within_response_target_has_no_notification():
    notifications = monitor_sla(
        [make_work_order()],
        [make_request(priority="P2")],
        now=CREATED + timedelta(hours=1, minutes=59),
    )

    assert notifications == []


def test_p3_and_p4_are_not_monitored():
    work_orders = [
        make_work_order("WO-001"),
        make_work_order("WO-002"),
    ]
    requests = [
        make_request("REQ-001", "P3"),
        make_request("REQ-002", "P4"),
    ]

    notifications = monitor_sla(
        work_orders,
        requests,
        now=CREATED + timedelta(hours=10),
    )

    assert notifications == []


def test_started_work_order_is_not_notified():
    notifications = monitor_sla(
        [make_work_order(started_at=CREATED + timedelta(minutes=5))],
        [make_request()],
        now=CREATED + timedelta(hours=2),
    )

    assert notifications == []


def test_work_order_already_in_progress_is_not_notified():
    notifications = monitor_sla(
        [make_work_order(status="in_progress")],
        [make_request()],
        now=CREATED + timedelta(hours=2),
    )

    assert notifications == []


def test_new_work_order_is_monitored():
    notifications = monitor_sla(
        [make_work_order(status="new")],
        [make_request()],
        now=CREATED + timedelta(hours=2),
    )

    assert len(notifications) == 1


def test_work_order_without_request_is_ignored():
    notifications = monitor_sla(
        [make_work_order(request_id="REQ-999")],
        [make_request()],
        now=CREATED + timedelta(hours=2),
    )

    assert notifications == []


def test_notification_contains_message():
    notifications = monitor_sla(
        [make_work_order()],
        [make_request()],
        now=CREATED + timedelta(minutes=30),
    )

    assert notifications[0]["message"]
