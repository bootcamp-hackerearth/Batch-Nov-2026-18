from datetime import datetime, timedelta, timezone

from models import BreakdownRequest, WorkOrder
from services.sla import SlaService

CREATED = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)
DUE_BY = CREATED + timedelta(hours=8)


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


def make_work_order():
    return WorkOrder(
        wo_id="WO-001",
        request_id="REQ-001",
        asset_id="A-001",
        status="assigned",
        skill_required="electrical",
        technician_id="T-001",
        lock_out_confirmed=False,
        lock_number=None,
        due_by=DUE_BY,
    )


def test_monitor_returns_notification_after_target():
    notifications = SlaService().monitor(
        [make_work_order()],
        [make_request()],
        now=CREATED + timedelta(minutes=30),
    )

    assert len(notifications) == 1
    assert notifications[0]["level"] == 1


def test_monitor_returns_no_notification_before_target():
    notifications = SlaService().monitor(
        [make_work_order()],
        [make_request()],
        now=CREATED + timedelta(minutes=29),
    )

    assert notifications == []
