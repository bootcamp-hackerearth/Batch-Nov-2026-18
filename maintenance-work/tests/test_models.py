from datetime import datetime, timezone

import pytest

from models import (
    Asset,
    BreakdownRequest,
    PartIssue,
    RepairRecord,
    Technician,
    WorkOrder,
)

DUE_BY = datetime(2026, 12, 4, 9, 0, tzinfo=timezone.utc)


def test_asset_rejects_invalid_criticality():
    with pytest.raises(ValueError):
        Asset("A-001", "Zone 1", "D", ["electrical"], ["CAUSE-01"])


def test_asset_rejects_invalid_energy_type():
    with pytest.raises(ValueError):
        Asset("A-001", "Zone 1", "A", ["pneumatic"], ["CAUSE-01"])


def test_breakdown_request_rejects_long_symptom():
    with pytest.raises(ValueError):
        BreakdownRequest(
            "A-001",
            "Operator",
            "x" * 501,
            "none",
            "none",
            "P3",
            "REQ-001",
        )


def test_breakdown_request_rejects_invalid_priority():
    with pytest.raises(ValueError):
        BreakdownRequest(
            "A-001",
            "Operator",
            "Pump stopped",
            "none",
            "none",
            "P5",
            "REQ-001",
        )


def test_work_order_rejects_invalid_status():
    with pytest.raises(ValueError):
        WorkOrder(
            "WO-001",
            "REQ-001",
            "A-001",
            "pending",
            "electrical",
            None,
            False,
            None,
            DUE_BY,
        )


def test_technician_rejects_invalid_shift():
    with pytest.raises(ValueError):
        Technician("T-001", ["electrical"], "Zone 1", "D", False)


@pytest.mark.parametrize("downtime_min", [-1, 1.5, True])
def test_repair_record_rejects_invalid_downtime(downtime_min):
    with pytest.raises(ValueError):
        RepairRecord(
            "WO-001",
            "CAUSE-01",
            "Replaced bearing",
            downtime_min,
            None,
            "T-001",
        )


def test_part_issue_stores_fields():
    part = PartIssue(1, "WO-001", "PART-001", 2, 19.99)

    assert part.id == 1
    assert part.wo_id == "WO-001"
    assert part.part_no == "PART-001"
    assert part.qty == 2
    assert part.unit_cost == 19.99


def test_asset_requires_lockout_with_energy_type():
    asset = Asset("A-001", "Zone 1", "A", ["electrical"], ["CAUSE-01"])

    assert asset.requires_lockout() is True


def test_asset_without_energy_types_does_not_require_lockout():
    asset = Asset("A-001", "Zone 1", "A", [], ["CAUSE-01"])

    assert asset.requires_lockout() is False


def test_technician_can_handle_matching_requirements():
    technician = Technician("T-001", ["electrical"], "Zone 1", "A", False)

    assert technician.can_handle("electrical", "A", "Zone 1") is True


def test_technician_cannot_handle_different_skill_shift_or_zone():
    technician = Technician("T-001", ["electrical"], "Zone 1", "A", False)

    assert technician.can_handle("mechanical", "A", "Zone 1") is False
    assert technician.can_handle("electrical", "B", "Zone 1") is False
    assert technician.can_handle("electrical", "A", "Zone 2") is False


def test_absent_technician_cannot_handle_work():
    technician = Technician("T-001", ["electrical"], "Zone 1", "A", False, True)

    assert technician.can_handle("electrical", "A", "Zone 1") is False


def test_work_order_open_and_closed_helpers():
    work_order = WorkOrder(
        "WO-001",
        "REQ-001",
        "A-001",
        "assigned",
        "electrical",
        None,
        False,
        None,
        DUE_BY,
    )

    assert work_order.is_open() is True
    assert work_order.is_closed() is False

    work_order.status = "closed"

    assert work_order.is_open() is False
    assert work_order.is_closed() is True


def test_part_issue_total_cost():
    part = PartIssue(1, "WO-001", "PART-001", 3, 2.5)

    assert part.total_cost() == 7.5


def test_models_have_dataclass_repr():
    asset = Asset("A-001", "Zone 1", "A", [], ["CAUSE-01"])

    assert repr(asset).startswith("Asset(")
