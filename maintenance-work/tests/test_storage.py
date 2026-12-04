from datetime import datetime
import json
import storage
from intake.request import Assets, Requests
from workorders.lifecycle import WorkOrder
from workorders.dispatch import Technician
from workorders.parts import PartIssue
from workorders.repair import RepairRecord


def test_load_data_when_file_does_not_exist(tmp_path, monkeypatch):
    monkeypatch.setattr(
        storage,
        "DATA_FILE",
        tmp_path / "maintenance_data.json"
    )

    data = storage.load_data()

    assert data == ([], [], [], [], [], [])


def test_save_and_load_data(tmp_path, monkeypatch):
    monkeypatch.setattr(
        storage,
        "DATA_FILE",
        tmp_path / "maintenance_data.json"
    )

    created_at = datetime(2026, 12, 3, 10, 0)
    due_by = datetime(2026, 12, 3, 12, 0)

    asset = Assets(
        asset_id="A001",
        zone="ZONE-1",
        criticality="A",
        energy_types=["mechanical"],
        cause_codes=["MOTOR_FAILURE"]
    )

    request = Requests(
        request_id="REQ001",
        asset_id="A001",
        reported_by="Operator1",
        symptom="Motor noise",
        safety_impact="none",
        production_impact="none",
        priority="P2",
        created_at=created_at
    )

    work_order = WorkOrder(
        wo_id="WO001",
        request_id="REQ001",
        asset_id="A001",
        status="assigned",
        skill_required="mechanical",
        technician_id="TECH001",
        lock_out_confirmed=True,
        lock_number="LOCK-101",
        due_by=due_by,
        started_at=datetime(2026, 12, 3, 10, 15),
        completed_at=datetime(2026, 12, 3, 11, 0),
        closed_at=datetime(2026, 12, 3, 11, 30)
    )

    technician = Technician(
        tech_id="TECH001",
        skills=["mechanical"],
        zone="ZONE-1",
        shift="A",
        on_call=True,
        absent=False
    )

    part_issue = PartIssue(
        id=1,
        wo_id="WO001",
        part_no="BRG-001",
        qty=2,
        unit_cost=500.0
    )

    repair_record = RepairRecord(
        wo_id="WO001",
        cause_code="MOTOR_FAILURE",
        action_taken="Replaced bearing",
        downtime_min=60,
        root_cause_text="Bearing worn out",
        closed_by="TECH001"
    )

    storage.save_data(
        [asset],
        [request],
        [work_order],
        [technician],
        [part_issue],
        [repair_record]
    )

    loaded_data = storage.load_data()

    assert loaded_data[0][0] == asset
    assert loaded_data[1][0] == request
    assert loaded_data[2][0] == work_order
    assert loaded_data[3][0] == technician
    assert loaded_data[4][0] == part_issue
    assert loaded_data[5][0] == repair_record

    assert loaded_data[1][0].created_at == created_at
    assert loaded_data[2][0].due_by == due_by

    assert loaded_data[2][0].started_at == work_order.started_at
    assert loaded_data[2][0].completed_at == work_order.completed_at
    assert loaded_data[2][0].closed_at == work_order.closed_at


def test_spare_stock_save_and_load(tmp_path, monkeypatch):
    monkeypatch.setattr(
        storage,
        "DATA_FILE",
        tmp_path / "maintenance_data.json"
    )

    spare_stock = {
        "MOTOR-BEARING": 10,
        "BELT-001": 5
    }

    storage.save_data(
        [], [], [], [], [], [],
        spare_stock=spare_stock
    )

    loaded_stock = storage.load_spare_stock()

    assert loaded_stock == spare_stock


def test_load_spare_stock_without_saved_stock(tmp_path, monkeypatch):
    file_path = tmp_path / "maintenance_data.json"

    monkeypatch.setattr(storage, "DATA_FILE", file_path)

    with open(file_path, "w") as file:
        json.dump({"assets": []}, file)

    assert storage.load_spare_stock() == {}