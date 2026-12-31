
import api.routes as routes
from api import create_app
from datetime import datetime, timezone, timedelta
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import Base, Asset, BreakdownRequest, WorkOrder, RepairRecord
from reports.mttr import get_mttr
from reports.repeats import get_repeat_failures
from sla.monitor import check_sla

from models import PartIssue
from models import SpareStock
from workorders.parts import issue_part

class FakeAsset:
    energy_types = ["mechanical"]


class FakeWorkOrder:
    wo_id = "TEST-WO-001"
    asset_id = "TEST-ASSET-001"
    status = "assigned"


class FakeDB:
    def __init__(self):
        self.work_order = FakeWorkOrder()
        self.asset = FakeAsset()

    def get(self, model, key):
        if model.__name__ == "WorkOrder":
            return self.work_order

        if model.__name__ == "Asset":
            return self.asset

    def commit(self):
        pass

    def close(self):
        pass


def test_T03_lockout_required(monkeypatch):
    fake_db = FakeDB()

    monkeypatch.setattr(
        routes,
        "SessionLocal",
        lambda: fake_db
    )

    app = create_app()
    client = app.test_client()

    response = client.post(
        "/api/v1/work-orders/TEST-WO-001/start",
        json={
            "lock_out_confirmed": False,
            "lock_number": "LOTO-TEST-001"
        }
    )

    assert response.status_code == 422
    assert fake_db.work_order.status == "assigned"


def test_T04_close_without_repair_record():
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/api/v1/work-orders/TEST-WO-002/close",
        json={}
    )

    assert response.status_code == 422


def test_T05_mttr_calculation():
    engine = create_engine("sqlite:///:memory:")
    TestingSession = sessionmaker(bind=engine)

    Base.metadata.create_all(engine)

    db = TestingSession()

    now = datetime.now(timezone.utc)

    asset = Asset(
        asset_id="MTTR-ASSET-001",
        zone="Zone A",
        criticality="A",
        energy_types=["mechanical"],
        cause_codes=["C001"]
    )
    db.add(asset)

    for i, downtime in enumerate([30, 90, 60], start=1):
        request = BreakdownRequest(
            request_id=f"MTTR-REQ-{i}",
            asset_id="MTTR-ASSET-001",
            reported_by="Test User",
            symptom="Machine breakdown",
            safety_impact="none",
            production_impact="partial",
            priority="P3"
        )
        db.add(request)

        work_order = WorkOrder(
            wo_id=f"MTTR-WO-{i}",
            request_id=f"MTTR-REQ-{i}",
            asset_id="MTTR-ASSET-001",
            status="closed",
            skill_required="Mechanical",
            due_by=now + timedelta(hours=1),
            closed_at=now
        )
        db.add(work_order)

        repair = RepairRecord(
            wo_id=f"MTTR-WO-{i}",
            cause_code="C001",
            action_taken="Repaired machine",
            downtime_min=downtime,
            closed_by="Test Technician"
        )
        db.add(repair)

    db.commit()

    result = get_mttr(db)

    assert result["mttr_min"] == 60
    assert result["count"] == 3

    db.close()
    engine.dispose()


def test_T06_repeat_failure():
    engine = create_engine("sqlite:///:memory:")
    TestingSession = sessionmaker(bind=engine)

    Base.metadata.create_all(engine)
    db = TestingSession()

    now = datetime.now(timezone.utc)

    asset = Asset(
        asset_id="REPEAT-ASSET-001",
        zone="Zone A",
        criticality="A",
        energy_types=["mechanical"],
        cause_codes=["C001"]
    )
    db.add(asset)

    for i, days_ago in enumerate([20, 0], start=1):
        request = BreakdownRequest(
            request_id=f"REPEAT-REQ-{i}",
            asset_id="REPEAT-ASSET-001",
            reported_by="Test User",
            symptom="Repeated machine breakdown",
            safety_impact="none",
            production_impact="partial",
            priority="P3",
            created_at=now - timedelta(days=days_ago)
        )
        db.add(request)

        work_order = WorkOrder(
            wo_id=f"REPEAT-WO-{i}",
            request_id=f"REPEAT-REQ-{i}",
            asset_id="REPEAT-ASSET-001",
            status="closed",
            skill_required="Mechanical",
            due_by=now + timedelta(hours=1),
            closed_at=now
        )
        db.add(work_order)

        repair = RepairRecord(
            wo_id=f"REPEAT-WO-{i}",
            cause_code="C001",
            action_taken="Machine repaired",
            downtime_min=30,
            closed_by="Test Technician"
        )
        db.add(repair)

    db.commit()

    result = get_repeat_failures(db, days=30)

    assert len(result) == 1
    assert result[0]["asset_id"] == "REPEAT-ASSET-001"
    assert result[0]["cause_code"] == "C001"
    assert set(result[0]["wo_ids"]) == {
        "REPEAT-WO-1",
        "REPEAT-WO-2"
    }

    db.close()
    engine.dispose()


def test_T07_p1_sla_notification():
    engine = create_engine("sqlite:///:memory:")
    TestingSession = sessionmaker(bind=engine)

    Base.metadata.create_all(engine)
    db = TestingSession()

    now = datetime.now(timezone.utc)

    asset = Asset(
        asset_id="SLA-ASSET-001",
        zone="Zone A",
        criticality="A",
        energy_types=["mechanical"],
        cause_codes=["C001"]
    )
    db.add(asset)

    request = BreakdownRequest(
        request_id="SLA-REQ-001",
        asset_id="SLA-ASSET-001",
        reported_by="Test User",
        symptom="Critical machine breakdown",
        safety_impact="major",
        production_impact="line_down",
        priority="P1",
        created_at=now - timedelta(minutes=31)
    )
    db.add(request)

    work_order = WorkOrder(
        wo_id="SLA-WO-001",
        request_id="SLA-REQ-001",
        asset_id="SLA-ASSET-001",
        status="assigned",
        skill_required="mechanical",
        due_by=now,
        started_at=None
    )
    db.add(work_order)

    db.commit()

    result = check_sla(db, current_time=now)

    assert len(result) == 1
    assert result[0]["wo_id"] == "SLA-WO-001"
    assert result[0]["priority"] == "P1"
    assert result[0]["notification"] == "Notify maintenance supervisor"

    db.close()
    engine.dispose()


def test_T08_parts_issue():
    engine = create_engine("sqlite:///:memory:")
    TestingSession = sessionmaker(bind=engine)

    Base.metadata.create_all(engine)
    db = TestingSession()

    now = datetime.now(timezone.utc)

    asset = Asset(
        asset_id="PART-ASSET-001",
        zone="Zone A",
        criticality="A",
        energy_types=["mechanical"],
        cause_codes=["C001"]
    )
    db.add(asset)

    request = BreakdownRequest(
        request_id="PART-REQ-001",
        asset_id="PART-ASSET-001",
        reported_by="Test User",
        symptom="Machine breakdown",
        safety_impact="minor",
        production_impact="partial",
        priority="P2",
        created_at=now
    )
    db.add(request)

    work_order = WorkOrder(
        wo_id="PART-WO-001",
        request_id="PART-REQ-001",
        asset_id="PART-ASSET-001",
        status="assigned",
        skill_required="mechanical",
        due_by=now
    )
    db.add(work_order)

    spare = SpareStock(
        part_no="BEARING-001",
        stock_qty=10,
        unit_cost=500
    )
    db.add(spare)

    db.commit()

    result = issue_part(
        db,
        wo_id="PART-WO-001",
        part_no="BEARING-001",
        qty=2,
        unit_cost=500
    )

    # Verify part issue
    assert "part_issue_id" in result

    part_issue = db.get(PartIssue, result["part_issue_id"])

    assert part_issue is not None
    assert part_issue.wo_id == "PART-WO-001"
    assert part_issue.part_no == "BEARING-001"
    assert part_issue.qty == 2
    assert part_issue.unit_cost == 500

    # Verify stock reduction
    db.refresh(spare)

    assert spare.stock_qty == 8
        # Verify insufficient stock validation
    with pytest.raises(ValueError, match="Insufficient spare stock"):
        issue_part(
            db,
            wo_id="PART-WO-001",
            part_no="BEARING-001",
            qty=20,
            unit_cost=500
        )

    # Verify stock remains unchanged
    db.refresh(spare)
    assert spare.stock_qty == 8

    db.close()
    engine.dispose()