from datetime import datetime, timedelta, timezone
import pytest

from mfg_cp06.models import Asset, RepairRecord, Technician, WorkOrder
from mfg_cp06.services import (
    calculate_due_by,
    calculate_mttr,
    calculate_priority,
    close_work_order,
    confirm_lockout_tagout,
    create_breakdown_request,
    dispatch_work_order,
    notify_supervisor_p1_sla,
    start_work_order,
)


def make_asset() -> Asset:
    return Asset(
        asset_id="AST-101",
        zone="Zone-A",
        criticality="high",
        energy_types=["electrical"],
        cause_codes=["BRG_WEAR", "OVERHEAT"],
    )


def test_priority_and_request_creation() -> None:
    assert calculate_priority("major", "none") == "P1"
    assert calculate_priority("none", "line_down") == "P1"
    assert calculate_priority("minor", "none") == "P2"
    assert calculate_priority("none", "partial") == "P2"
    assert calculate_priority("none", "none") == "P4"

    req = create_breakdown_request(
        request_id="REQ-1",
        asset_id="AST-101",
        reported_by="OP-09",
        symptom="Motor overheating",
        safety_impact="minor",
        production_impact="none",
    )
    assert req.priority == "P2"


def test_dispatch_and_loto_and_closure() -> None:
    asset = make_asset()
    req = create_breakdown_request(
        request_id="REQ-2",
        asset_id=asset.asset_id,
        reported_by="OP-09",
        symptom="Bearing noise",
        safety_impact="none",
        production_impact="none",
        created_at=datetime(2026, 12, 3, 8, 0, tzinfo=timezone.utc),
    )
    wo = WorkOrder(
        wo_id="WO-1",
        request_id=req.request_id,
        asset_id=asset.asset_id,
        skill_required="electrical",
        due_by=calculate_due_by(req.created_at, req.priority),
    )
    techs = [
        Technician(tech_id="T-1", skills=["electrical"], zone="Zone-A", shift="Day"),
        Technician(tech_id="T-2", skills=["electrical"], zone="Zone-B", shift="Day"),
    ]

    dispatch_work_order(wo, asset, techs, active_shift="Day")
    assert wo.technician_id == "T-1"
    assert wo.status == "assigned"

    with pytest.raises(PermissionError):
        start_work_order(wo, asset)

    confirm_lockout_tagout(wo, "LOTO-77")
    start_work_order(wo, asset, timestamp=datetime(2026, 12, 3, 8, 15, tzinfo=timezone.utc))
    assert wo.status == "in_progress"

    repair = RepairRecord(
        wo_id="WO-1",
        cause_code="BRG_WEAR",
        action_taken="Replaced bearing",
        downtime_min=45,
        closed_by="T-1",
    )
    closed_wo, is_repeat = close_work_order(
        work_order=wo,
        asset=asset,
        request=req,
        repair=repair,
        closed_at=datetime(2026, 12, 3, 9, 0, tzinfo=timezone.utc),
    )
    assert closed_wo.status == "closed"
    assert is_repeat is False
    assert calculate_mttr([closed_wo], [repair]) == 45.0


def test_p1_sla_alert() -> None:
    t0 = datetime(2026, 12, 3, 8, 0, tzinfo=timezone.utc)
    wo = WorkOrder(
        wo_id="WO-P1",
        request_id="REQ-P1",
        asset_id="AST-101",
        status="assigned",
        due_by=calculate_due_by(t0, "P1"),
    )
    alerts = notify_supervisor_p1_sla([wo], now=t0 + timedelta(minutes=31))
    assert len(alerts) == 1