from datetime import datetime, timezone

import pytest

from exceptions import LockoutRequiredError, NoTechnicianError
from models import Asset, PartIssue, RepairRecord, Technician, WorkOrder
from services.work_orders import WorkOrderService

DUE_BY = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)


def make_asset(energy_types=None):
    return Asset("A-001", "Zone 1", "A", energy_types or [], ["CAUSE-01"])


def make_work_order(
    status="new",
    lock_out_confirmed=False,
    lock_number=None,
):
    return WorkOrder(
        wo_id="WO-001",
        request_id="REQ-001",
        asset_id="A-001",
        status=status,
        skill_required="electrical",
        technician_id=None if status == "new" else "T-001",
        lock_out_confirmed=lock_out_confirmed,
        lock_number=lock_number,
        due_by=DUE_BY,
    )


def make_technician(
    tech_id="T-001",
    zone="Zone 1",
    shift="A",
    skills=None,
    on_call=False,
):
    return Technician(tech_id, skills or ["electrical"], zone, shift, on_call)


def make_repair_record(wo_id="WO-001"):
    return RepairRecord(wo_id, "CAUSE-01", "Fixed", 30, "Wear", "T-001")


def make_part(part_no="PART-001", qty=2, unit_cost=10.0):
    return PartIssue(1, "WO-001", part_no, qty, unit_cost)


def test_lifecycle_methods_delegate():
    service = WorkOrderService()
    work_order = make_work_order("new")
    asset = make_asset(["electrical"])

    service.assign(work_order, "T-001")
    assert work_order.status == "assigned"

    service.confirm_lockout(work_order, "LOCK-001")
    service.start(work_order, asset)
    assert work_order.status == "in_progress"
    assert work_order.started_at is not None

    service.request_parts(work_order)
    assert work_order.status == "waiting_parts"

    service.resume(work_order)
    assert work_order.status == "in_progress"

    service.complete(work_order)
    assert work_order.status == "completed"
    assert work_order.completed_at is not None

    service.close(work_order, make_repair_record(), asset)
    assert work_order.status == "closed"
    assert work_order.closed_at is not None


def test_dispatch_returns_qualified_technician():
    service = WorkOrderService()

    technician = service.dispatch(
        [make_technician()],
        [],
        make_asset(),
        "electrical",
        "A",
        "P2",
    )

    assert technician.tech_id == "T-001"


def test_dispatch_raises_when_no_technician_available():
    service = WorkOrderService()

    with pytest.raises(NoTechnicianError):
        service.dispatch(
            [],
            [],
            make_asset(),
            "electrical",
            "A",
            "P2",
        )


def test_validate_lockout_delegates():
    service = WorkOrderService()

    with pytest.raises(LockoutRequiredError):
        service.validate_lockout(
            make_asset(["electrical"]),
            make_work_order("assigned"),
        )


def test_close_work_order_delegates_and_charges_parts():
    service = WorkOrderService()
    work_order = make_work_order("completed")
    stock = {"PART-001": 5}

    repair_record = service.close_work_order(
        work_order=work_order,
        asset=make_asset(),
        priority="P3",
        cause_code="CAUSE-01",
        action_taken="Fixed",
        downtime_min=30,
        root_cause_text=None,
        closed_by="T-001",
        parts_used=[make_part()],
        stock=stock,
    )

    assert repair_record.wo_id == "WO-001"
    assert stock == {"PART-001": 3}
    assert work_order.parts_cost == 20.0
    assert work_order.status == "closed"


def test_consume_parts_delegates():
    service = WorkOrderService()
    stock = {"PART-001": 5}

    service.consume_parts(stock, [make_part()])

    assert stock == {"PART-001": 3}
