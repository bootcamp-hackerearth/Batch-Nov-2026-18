from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _loader import load_mod

calculate_priority = load_mod("intake/priority.py", "mw_intake_priority").calculate_priority
submit_breakdown_request = load_mod("intake/request.py", "mw_intake_request").submit_breakdown_request
models_mod = load_mod("models.py", "mw_models")
Asset, RepairRecord, Technician, WorkOrder = (
    models_mod.Asset,
    models_mod.RepairRecord,
    models_mod.Technician,
    models_mod.WorkOrder,
)
calculate_mttr = load_mod("reports/mttr.py", "mw_reports_mttr").calculate_mttr
has_repeat_failure = load_mod("reports/repeats.py", "mw_reports_repeats").has_repeat_failure
generate_seed_data = load_mod("scripts/seed.py", "mw_scripts_seed").generate_seed_data
sla_mod = load_mod("sla/monitor.py", "mw_sla_monitor")
calculate_due_by, monitor_unstarted_p1_sla = sla_mod.calculate_due_by, sla_mod.monitor_unstarted_p1_sla
dispatch_work_order = load_mod("workorders/dispatch.py", "mw_wo_dispatch").dispatch_work_order
transition_work_order = load_mod("workorders/lifecycle.py", "mw_wo_lifecycle").transition_work_order
lockout_mod = load_mod("workorders/lockout.py", "mw_wo_lockout")
confirm_lockout, start_work_order_safely = lockout_mod.confirm_lockout, lockout_mod.start_work_order_safely
close_work_order_with_repair = load_mod("workorders/repair.py", "mw_wo_repair").close_work_order_with_repair


def test_t01_seed_counts_and_determinism() -> None:
    assets_a, techs_a = generate_seed_data(42)
    assets_b, techs_b = generate_seed_data(42)
    assert len(assets_a) == 40
    assert len(techs_a) == 12
    assert assets_a == assets_b
    assert techs_a == techs_b


def test_t02_intake_and_priority() -> None:
    assert calculate_priority("major", "none") == "P1"
    assert calculate_priority("none", "line_down") == "P1"
    assert calculate_priority("minor", "partial") == "P2"
    assert calculate_priority("none", "none") == "P4"
    req = submit_breakdown_request(
        request_id="REQ-100",
        asset_id="AST-001",
        reported_by="OP-1",
        symptom="Hydraulic line pressure drop",
        safety_impact="none",
        production_impact="line_down",
    )
    assert req.priority == "P1"


def test_t03_lifecycle_transitions() -> None:
    wo = WorkOrder(wo_id="WO-100", request_id="REQ-100", asset_id="AST-001")
    transition_work_order(wo, "assigned")
    transition_work_order(wo, "in_progress")
    assert wo.status == "in_progress"
    assert wo.started_at is not None
    with pytest.raises(ValueError):
        transition_work_order(wo, "closed")


def test_t04_dispatch_ranking() -> None:
    asset = Asset(asset_id="AST-001", zone="Zone-A", criticality="high", energy_types=["electrical"], cause_codes=["OVERHEAT"])
    wo = WorkOrder(wo_id="WO-101", request_id="REQ-101", asset_id="AST-001", skill_required="electrical")
    techs = [
        Technician(tech_id="T-FAR", skills=["electrical"], zone="Zone-C", shift="Day"),
        Technician(tech_id="T-NEAR", skills=["electrical"], zone="Zone-A", shift="Day"),
    ]
    dispatch_work_order(wo, asset, techs, active_shift="Day")
    assert wo.technician_id == "T-NEAR"
    assert wo.status == "assigned"


def test_t05_lockout_enforcement() -> None:
    asset = Asset(asset_id="AST-001", zone="Zone-A", criticality="high", energy_types=["hydraulic"], cause_codes=["LEAK_HYD"])
    wo = WorkOrder(wo_id="WO-102", request_id="REQ-102", asset_id="AST-001", status="assigned", skill_required="hydraulic")
    with pytest.raises(PermissionError):
        start_work_order_safely(wo, asset)
    confirm_lockout(wo, "LOCK-09")
    start_work_order_safely(wo, asset)
    assert wo.status == "in_progress"


def test_t06_repair_closure_and_repeat_detection() -> None:
    t0 = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
    asset = Asset(asset_id="AST-001", zone="Zone-A", criticality="high", energy_types=["electrical"], cause_codes=["OVERHEAT"])
    req = submit_breakdown_request("REQ-103", "AST-001", "OP-2", "Overheating", "none", "line_down", created_at=t0)
    wo = WorkOrder(wo_id="WO-103", request_id="REQ-103", asset_id="AST-001", status="in_progress", skill_required="electrical")
    prior = [(RepairRecord(wo_id="WO-090", cause_code="OVERHEAT", action_taken="Cleaned fan", downtime_min=20), t0 - timedelta(days=5))]
    assert has_repeat_failure("OVERHEAT", t0 + timedelta(hours=1), prior) is True
    repair = RepairRecord(wo_id="WO-103", cause_code="OVERHEAT", action_taken="Replaced cooling fan", downtime_min=30, root_cause_text="Clogged intake filter")
    closed_wo, is_repeat = close_work_order_with_repair(wo, asset, req, repair, closed_at=t0 + timedelta(hours=1), prior_repairs=prior)
    assert closed_wo.status == "closed"
    assert is_repeat is True


def test_t07_mttr_calculation() -> None:
    w1 = WorkOrder(wo_id="WO-1", request_id="R-1", asset_id="A-1", status="closed")
    w2 = WorkOrder(wo_id="WO-2", request_id="R-2", asset_id="A-2", status="closed")
    recs = [
        RepairRecord(wo_id="WO-1", cause_code="C1", action_taken="Fix 1", downtime_min=30),
        RepairRecord(wo_id="WO-2", cause_code="C2", action_taken="Fix 2", downtime_min=90),
    ]
    assert calculate_mttr([w1, w2], recs) == 60.0


def test_t08_sla_monitor() -> None:
    t0 = datetime(2026, 12, 4, 8, 0, tzinfo=timezone.utc)
    wo = WorkOrder(wo_id="WO-SLA", request_id="R-SLA", asset_id="A-1", status="assigned", due_by=calculate_due_by(t0, "P1"))
    alerts = monitor_unstarted_p1_sla([wo], now=t0 + timedelta(minutes=35))
    assert len(alerts) == 1
