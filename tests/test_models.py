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
