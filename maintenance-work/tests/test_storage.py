import json
from datetime import datetime, timezone

import storage
from models import (
    Asset,
    BreakdownRequest,
    PartIssue,
    RepairRecord,
    Technician,
    WorkOrder,
)


CREATED_AT = datetime(2026, 12, 3, 10, 0, tzinfo=timezone.utc)
DUE_BY = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)


def make_asset():
    return Asset("A-001", "Zone 1", "A", ["electrical"], ["CAUSE-01"])


def make_request():
    return BreakdownRequest(
        asset_id="A-001",
        reported_by="Operator",
        symptom="Motor noise",
        safety_impact="none",
        production_impact="none",
        priority="P2",
        request_id="REQ-001",
        created_at=CREATED_AT,
    )


def make_work_order():
    return WorkOrder(
        wo_id="WO-001",
        request_id="REQ-001",
        asset_id="A-001",
        status="closed",
        skill_required="electrical",
        technician_id="T-001",
        lock_out_confirmed=True,
        lock_number="LOCK-001",
        due_by=DUE_BY,
        started_at=CREATED_AT,
        completed_at=CREATED_AT,
        closed_at=DUE_BY,
    )


def make_technician():
    return Technician(
        "T-001",
        ["electrical"],
        "Zone 1",
        "A",
        True,
        True,
    )


def make_part_issue():
    return PartIssue(1, "WO-001", "PART-001", 2, 19.99)


def make_repair_record():
    return RepairRecord(
        wo_id="WO-001",
        cause_code="CAUSE-01",
        action_taken="Replaced bearing",
        downtime_min=45,
        root_cause_text="Bearing wear",
        closed_by="T-001",
    )


def test_load_data_when_file_does_not_exist(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_FILE", tmp_path / "missing.json")

    assert storage.load_data() == ([], [], [], [], [], [])
    assert storage.load_spare_stock() == {}


def test_save_and_load_data(tmp_path, monkeypatch):
    data_file = tmp_path / "maintenance_data.json"
    monkeypatch.setattr(storage, "DATA_FILE", data_file)

    asset = make_asset()
    request = make_request()
    work_order = make_work_order()
    technician = make_technician()
    part_issue = make_part_issue()
    repair_record = make_repair_record()
    spare_stock = {"PART-001": 10, "PART-002": 5}

    storage.save_data(
        [asset],
        [request],
        [work_order],
        [technician],
        [part_issue],
        [repair_record],
        spare_stock=spare_stock,
    )

    loaded = storage.load_data()

    assert loaded == (
        [asset],
        [request],
        [work_order],
        [technician],
        [part_issue],
        [repair_record],
    )
    assert storage.load_spare_stock() == spare_stock


def test_save_writes_iso_datetimes(tmp_path, monkeypatch):
    data_file = tmp_path / "maintenance_data.json"
    monkeypatch.setattr(storage, "DATA_FILE", data_file)

    storage.save_data(
        [],
        [make_request()],
        [make_work_order()],
        [],
        [],
        [],
    )

    data = json.loads(data_file.read_text(encoding="utf-8"))

    assert data["requests"][0]["created_at"] == CREATED_AT.isoformat()
    assert data["work_orders"][0]["due_by"] == DUE_BY.isoformat()
    assert data["work_orders"][0]["started_at"] == CREATED_AT.isoformat()
    assert data["work_orders"][0]["completed_at"] == CREATED_AT.isoformat()
    assert data["work_orders"][0]["closed_at"] == DUE_BY.isoformat()


def test_save_creates_missing_parent_directory(tmp_path, monkeypatch):
    data_file = tmp_path / "nested" / "maintenance_data.json"
    monkeypatch.setattr(storage, "DATA_FILE", data_file)

    storage.save_data([], [], [], [], [], [])

    assert data_file.exists()
