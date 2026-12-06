from datetime import datetime, timezone

from models import Asset, Technician, WorkOrder
from workorders.dispatch import dispatch_technician

DUE_BY = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)


def make_asset(zone="Zone 1"):
    return Asset("A-001", zone, "A", [], ["CAUSE-01"])


def make_technician(
    tech_id="T-001",
    skills=None,
    zone="Zone 1",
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


def make_work_order(
    wo_id="WO-001",
    status="assigned",
    technician_id="T-001",
):
    return WorkOrder(
        wo_id=wo_id,
        request_id="REQ-001",
        asset_id="A-001",
        status=status,
        skill_required="electrical",
        technician_id=technician_id,
        lock_out_confirmed=False,
        lock_number=None,
        due_by=DUE_BY,
    )


def test_t02_dispatch_selects_matching_shift_skill_and_zone():
    technicians = [
        make_technician("T-001"),
        make_technician("T-002", skills=["mechanical"]),
        make_technician("T-003", shift="B"),
        make_technician("T-004", zone="Zone 2"),
    ]

    technician = dispatch_technician(
        technicians,
        [],
        make_asset(),
        "electrical",
        "A",
        "P2",
    )

    assert technician.tech_id == "T-001"


def test_dispatch_excludes_absent_technicians():
    technicians = [make_technician("T-001"), make_technician("T-002")]

    technician = dispatch_technician(
        technicians,
        [],
        make_asset(),
        "electrical",
        "A",
        "P2",
        absent_tech_ids={"T-001"},
    )

    assert technician.tech_id == "T-002"


def test_dispatch_excludes_technicians_marked_absent():
    technicians = [
        make_technician("T-001", absent=True),
        make_technician("T-002"),
    ]

    technician = dispatch_technician(
        technicians,
        [],
        make_asset(),
        "electrical",
        "A",
        "P2",
    )

    assert technician.tech_id == "T-002"


def test_dispatch_returns_none_without_same_zone_candidate():
    technicians = [make_technician("T-001", zone="Zone 2")]

    assert (
        dispatch_technician(
            technicians,
            [],
            make_asset(),
            "electrical",
            "A",
            "P2",
        )
        is None
    )


def test_dispatch_returns_none_without_matching_skill():
    technicians = [make_technician("T-001", skills=["mechanical"])]

    assert (
        dispatch_technician(
            technicians,
            [],
            make_asset(),
            "electrical",
            "A",
            "P2",
        )
        is None
    )


def test_dispatch_p1_falls_back_to_on_call_technician():
    technicians = [make_technician("T-001", shift="B", on_call=True)]

    technician = dispatch_technician(
        technicians,
        [],
        make_asset(),
        "electrical",
        "A",
        "P1",
    )

    assert technician.tech_id == "T-001"


def test_dispatch_p2_does_not_fall_back_to_on_call_technician():
    technicians = [make_technician("T-001", shift="B", on_call=True)]

    assert (
        dispatch_technician(
            technicians,
            [],
            make_asset(),
            "electrical",
            "A",
            "P2",
        )
        is None
    )


def test_dispatch_prefers_technician_with_fewer_open_work_orders():
    technicians = [make_technician("T-001"), make_technician("T-002")]
    work_orders = [
        make_work_order("WO-001", "assigned", "T-001"),
        make_work_order("WO-002", "in_progress", "T-001"),
    ]

    technician = dispatch_technician(
        technicians,
        work_orders,
        make_asset(),
        "electrical",
        "A",
        "P2",
    )

    assert technician.tech_id == "T-002"


def test_dispatch_ignores_closed_work_orders_when_counting():
    technicians = [make_technician("T-001"), make_technician("T-002")]
    work_orders = [make_work_order("WO-001", "closed", "T-001")]

    technician = dispatch_technician(
        technicians,
        work_orders,
        make_asset(),
        "electrical",
        "A",
        "P2",
    )

    assert technician.tech_id == "T-001"
