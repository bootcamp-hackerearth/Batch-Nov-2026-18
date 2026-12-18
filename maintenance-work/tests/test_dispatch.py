
from datetime import datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import (
    Base,
    Asset,
    BreakdownRequest,
    WorkOrder,
    Technician
)
from workorders.dispatch import assign_technician


def test_T02_dispatch_qualified_technician():
    engine = create_engine("sqlite:///:memory:")
    TestingSession = sessionmaker(bind=engine)

    Base.metadata.create_all(engine)
    db = TestingSession()

    asset = Asset(
        asset_id="DISPATCH-ASSET-001",
        zone="Zone A",
        criticality="B",
        energy_types=["mechanical"],
        cause_codes=["C001"]
    )
    db.add(asset)

    request = BreakdownRequest(
        request_id="DISPATCH-REQ-001",
        asset_id="DISPATCH-ASSET-001",
        reported_by="Test User",
        symptom="Motor problem",
        safety_impact="none",
        production_impact="partial",
        priority="P2"
    )
    db.add(request)

    work_order = WorkOrder(
        wo_id="DISPATCH-WO-001",
        request_id="DISPATCH-REQ-001",
        asset_id="DISPATCH-ASSET-001",
        status="new",
        skill_required="mechanical",
        due_by=datetime.now(timezone.utc)
    )
    db.add(work_order)

    qualified = Technician(
        tech_id="TECH001",
        skills=["mechanical"],
        zone="Zone A",
        shift="A",
        on_call=False
    )

    unqualified = Technician(
        tech_id="TECH002",
        skills=["electrical"],
        zone="Zone A",
        shift="A",
        on_call=False
    )

    db.add_all([qualified, unqualified])
    db.commit()

    result = assign_technician(
        db,
        "DISPATCH-WO-001",
        "A"
    )

    assert result == "TECH001"
    assert work_order.status == "assigned"
    assert work_order.technician_id == "TECH001"

    db.close()
    engine.dispose()
