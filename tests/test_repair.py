from datetime import datetime, timezone

import pytest

from models import Asset, PartIssue, WorkOrder
from workorders.repair import close_work_order

DUE_BY = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)


def make_asset():
    return Asset("A-001", "Zone 1", "A", [], ["CAUSE-01"])


def make_work_order(status="completed"):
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


def make_part(part_no="PART-001", qty=1, unit_cost=10.0):
    return PartIssue(1, "WO-001", part_no, qty, unit_cost)


def test_t04_close_work_order_creates_repair_record():
    repair_record = close_work_order(
        work_order=make_work_order(),
        asset=make_asset(),
        priority="P2",
        cause_code="CAUSE-01",
        action_taken="Replaced bearing",
        downtime_min=45,
        root_cause_text="Bearing wear",
        closed_by="T-001",
        parts_used=[],
        stock={},
    )

    assert repair_record.wo_id == "WO-001"
    assert repair_record.cause_code == "CAUSE-01"
    assert repair_record.action_taken == "Replaced bearing"
    assert repair_record.downtime_min == 45
    assert repair_record.root_cause_text == "Bearing wear"
    assert repair_record.closed_by == "T-001"


def test_close_work_order_closes_work_order_and_sets_closed_at():
    work_order = make_work_order()

    close_work_order(
        work_order=work_order,
        asset=make_asset(),
        priority="P3",
        cause_code="CAUSE-01",
        action_taken="Fixed",
        downtime_min=10,
        root_cause_text=None,
        closed_by="T-001",
        parts_used=[],
        stock={},
    )

    assert work_order.status == "closed"
    assert work_order.closed_at is not None


def test_t04_close_work_order_requires_action_taken():
    with pytest.raises(ValueError):
        close_work_order(
            work_order=make_work_order(),
            asset=make_asset(),
            priority="P3",
            cause_code="CAUSE-01",
            action_taken="",
            downtime_min=10,
            root_cause_text=None,
            closed_by="T-001",
            parts_used=[],
            stock={},
        )


def test_close_work_order_requires_cause_code_on_asset():
    with pytest.raises(ValueError):
        close_work_order(
            work_order=make_work_order(),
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


@pytest.mark.parametrize("downtime_min", [-1, 1.5, True])
def test_close_work_order_rejects_invalid_downtime(downtime_min):
    with pytest.raises(ValueError):
        close_work_order(
            work_order=make_work_order(),
            asset=make_asset(),
            priority="P3",
            cause_code="CAUSE-01",
            action_taken="Fixed",
            downtime_min=downtime_min,
            root_cause_text=None,
            closed_by="T-001",
            parts_used=[],
            stock={},
        )


@pytest.mark.parametrize("priority", ["P1", "P2"])
def test_close_work_order_requires_root_cause_for_p1_and_p2(priority):
    with pytest.raises(ValueError):
        close_work_order(
            work_order=make_work_order(),
            asset=make_asset(),
            priority=priority,
            cause_code="CAUSE-01",
            action_taken="Fixed",
            downtime_min=10,
            root_cause_text=None,
            closed_by="T-001",
            parts_used=[],
            stock={},
        )


def test_close_work_order_allows_missing_root_cause_for_p3():
    repair_record = close_work_order(
        work_order=make_work_order(),
        asset=make_asset(),
        priority="P3",
        cause_code="CAUSE-01",
        action_taken="Fixed",
        downtime_min=10,
        root_cause_text=None,
        closed_by="T-001",
        parts_used=[],
        stock={},
    )

    assert repair_record.root_cause_text is None


def test_close_work_order_rejects_work_order_not_completed():
    with pytest.raises(ValueError):
        close_work_order(
            work_order=make_work_order("in_progress"),
            asset=make_asset(),
            priority="P3",
            cause_code="CAUSE-01",
            action_taken="Fixed",
            downtime_min=10,
            root_cause_text=None,
            closed_by="T-001",
            parts_used=[],
            stock={},
        )


def test_close_work_order_consumes_parts_stock():
    stock = {"PART-001": 5, "PART-002": 4}
    parts_used = [
        make_part("PART-001", 2, 10.0),
        make_part("PART-002", 3, 2.5),
    ]

    close_work_order(
        work_order=make_work_order(),
        asset=make_asset(),
        priority="P3",
        cause_code="CAUSE-01",
        action_taken="Fixed",
        downtime_min=10,
        root_cause_text=None,
        closed_by="T-001",
        parts_used=parts_used,
        stock=stock,
    )

    assert stock == {"PART-001": 3, "PART-002": 1}


def test_close_work_order_charges_parts_cost():
    work_order = make_work_order()
    parts_used = [
        make_part("PART-001", 2, 10.0),
        make_part("PART-002", 3, 2.5),
    ]

    close_work_order(
        work_order=work_order,
        asset=make_asset(),
        priority="P3",
        cause_code="CAUSE-01",
        action_taken="Fixed",
        downtime_min=10,
        root_cause_text=None,
        closed_by="T-001",
        parts_used=parts_used,
        stock={"PART-001": 5, "PART-002": 4},
    )

    assert work_order.parts_cost == 27.5


def test_close_work_order_without_parts_leaves_cost_at_zero():
    work_order = make_work_order()

    close_work_order(
        work_order=work_order,
        asset=make_asset(),
        priority="P3",
        cause_code="CAUSE-01",
        action_taken="Fixed",
        downtime_min=10,
        root_cause_text=None,
        closed_by="T-001",
        parts_used=[],
        stock={},
    )

    assert work_order.parts_cost == 0.0


def test_close_work_order_rejects_insufficient_stock_without_closing():
    work_order = make_work_order()
    stock = {"PART-001": 1}

    with pytest.raises(ValueError):
        close_work_order(
            work_order=work_order,
            asset=make_asset(),
            priority="P3",
            cause_code="CAUSE-01",
            action_taken="Fixed",
            downtime_min=10,
            root_cause_text=None,
            closed_by="T-001",
            parts_used=[make_part("PART-001", 2)],
            stock=stock,
        )

    assert stock == {"PART-001": 1}
    assert work_order.status == "completed"
