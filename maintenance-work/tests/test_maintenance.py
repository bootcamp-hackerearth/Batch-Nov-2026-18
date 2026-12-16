# tests/test_maintenance.py: Pytest suite covering intake, priority, lifecycle, dispatch, LOTO, parts, SLA, and reports.
# Verifies all core business rules, error cases, and seed data generation.
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
from unittest.mock import Mock, patch

import pytest
import requests

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from errors import (
    InvalidTransitionError,
    LockoutRequiredError,
    NoTechnicianError,
    PartStockError,
    RepairRecordError,
    ValidationError,
)
from intake.priority import calculate_priority, update_priority
from intake.request import create_breakdown_request
from models import Asset, RepairRecord, SparePart, Technician, WorkOrder
from reports.mttr import calculate_mttr, load_report_json, save_report_json
from reports.repeats import find_repeat_failures
from scripts.seed import generate_breakdowns, seed_assets, seed_technicians
from sla.monitor import check_p1_sla, send_supervisor_alert
from workorders.dispatch import assign_technician
from workorders.lifecycle import transition_status
from workorders.lockout import start_work
from workorders.parts import issue_part, receive_parts, request_parts
from workorders.repair import close_work_order, complete_work_order


def test_t01_priority_matrix():
    # T-01: Safety major, production none, asset criticality B -> P1
    assert calculate_priority('major', 'none', 'B') == 'P1'
    assert calculate_priority('none', 'line_down', 'C') == 'P1'
    assert calculate_priority('minor', 'none', 'C') == 'P2'
    assert calculate_priority('none', 'none', 'A') == 'P2'
    assert calculate_priority('none', 'none', 'B') == 'P3'
    assert calculate_priority('none', 'other', 'B') == 'P4'


def test_breakdown_validation_and_locked_priority():
    asset = Asset('AST-1', 'Zone-A', 'B', ['mechanical'], ['BEARING_WEAR'])
    with pytest.raises(ValidationError):
        create_breakdown_request(asset, 'op1', 'x' * 501, 'minor', 'none')
    with pytest.raises(ValidationError):
        create_breakdown_request(asset, 'op1', 'Noise', 'bad_impact', 'none')

    open_wo = WorkOrder('WO-2', 'REQ-2', 'AST-1', status='assigned', priority='P1')
    with pytest.raises(InvalidTransitionError):
        update_priority(open_wo, 'P4', role='technician')
    assert update_priority(open_wo, 'P2', role='supervisor').priority == 'P2'

    closed_wo = WorkOrder('WO-1', 'REQ-1', 'AST-1', status='closed', priority='P2')
    with pytest.raises(InvalidTransitionError):
        update_priority(closed_wo, 'P1')


def test_t02_dispatch():
    # T-02: Two technicians — one with skill in the same zone, one without -> skilled assigned
    asset = Asset('AST-1', 'Zone-A', 'B', ['mechanical'], ['BEARING_WEAR'])
    wo = WorkOrder('WO-1', 'REQ-1', 'AST-1', status='new', priority='P2', skill_required='mechanical')
    techs = [
        Technician('T-UNSKILLED', ['electrical'], 'Zone-A', 'A'),
        Technician('T-SKILLED', ['mechanical'], 'Zone-A', 'A'),
    ]
    assigned = assign_technician(wo, asset, techs, open_work_orders={'T-SKILLED': 1}, current_shift='A')
    assert assigned.tech_id == 'T-SKILLED'
    assert wo.technician_id == 'T-SKILLED'
    assert wo.status == 'assigned'


def test_dispatch_p1_on_call_and_lifecycle_rules():
    asset = Asset('AST-1', 'Zone-A', 'A', ['electrical'], ['SHORT'])
    wo = WorkOrder('WO-1', 'REQ-1', 'AST-1', status='new', priority='P1', skill_required='electrical')
    on_call_tech = Technician('T-ONCALL', ['electrical'], 'Zone-B', 'B', on_call=True)

    assigned = assign_technician(wo, asset, [on_call_tech], open_work_orders={}, current_shift='A')
    assert assigned.tech_id == 'T-ONCALL'

    with pytest.raises(InvalidTransitionError):
        transition_status(wo, 'closed')

    no_match_wo = WorkOrder('WO-2', 'REQ-2', 'AST-1', status='new', priority='P3', skill_required='hydraulic')
    with pytest.raises(NoTechnicianError):
        assign_technician(no_match_wo, asset, [on_call_tech], open_work_orders={}, current_shift='A')
    assert no_match_wo.supervisor_notified is True


def test_t03_lockout_required():
    # T-03: Start a mechanical asset without lock_out_confirmed -> LockoutRequiredError (422)
    asset = Asset('AST-1', 'Zone-A', 'B', ['mechanical'], ['BELT_SLIP'])
    wo = WorkOrder('WO-1', 'REQ-1', 'AST-1', status='assigned', priority='P2')
    with pytest.raises(LockoutRequiredError):
        start_work(wo, asset, lock_out_confirmed=False, lock_number=None)

    start_work(wo, asset, lock_out_confirmed=True, lock_number='LOTO-09')
    assert wo.status == 'in_progress'


def test_t04_close_without_record_and_repair_rules():
    # T-04: Complete work order; close with no repair record -> RepairRecordError (422)
    asset = Asset('AST-1', 'Zone-A', 'B', ['mechanical'], ['BELT_SLIP'])
    wo = WorkOrder('WO-1', 'REQ-1', 'AST-1', status='in_progress', priority='P2')
    complete_work_order(wo, action_taken='Replaced belt')
    assert wo.status == 'completed'

    with pytest.raises(RepairRecordError):
        close_work_order(wo, asset, repair_record=None)

    bad_cause = RepairRecord('WO-1', 'WRONG_CODE', 'Replaced belt', 45, 'tech1', 'Wear')
    with pytest.raises(RepairRecordError):
        close_work_order(wo, asset, bad_cause)

    neg_downtime = RepairRecord('WO-1', 'BELT_SLIP', 'Replaced belt', -5, 'tech1', 'Wear')
    with pytest.raises(ValidationError):
        close_work_order(wo, asset, neg_downtime)

    missing_root = RepairRecord('WO-1', 'BELT_SLIP', 'Replaced belt', 45, 'tech1', None)
    with pytest.raises(RepairRecordError):
        close_work_order(wo, asset, missing_root)

    valid_record = RepairRecord('WO-1', 'BELT_SLIP', 'Replaced belt', 45, 'tech1', 'Belt stretched')
    close_work_order(wo, asset, valid_record)
    assert wo.status == 'closed'


def test_t05_mttr_example(tmp_path):
    # T-05: Closed work orders with downtime 30, 90, 60 -> MTTR = 60, count = 3
    wos = [
        WorkOrder('WO-1', 'R1', 'A1', status='closed'),
        WorkOrder('WO-2', 'R2', 'A1', status='closed'),
        WorkOrder('WO-3', 'R3', 'A1', status='closed'),
    ]
    records = [
        RepairRecord('WO-1', 'C1', 'Fix 1', 30, 'tech1'),
        RepairRecord('WO-2', 'C1', 'Fix 2', 90, 'tech1'),
        RepairRecord('WO-3', 'C1', 'Fix 3', 60, 'tech1'),
    ]
    result = calculate_mttr(wos, records)
    assert result == {'mttr_min': 60.0, 'count': 3}

    out_path = tmp_path / 'mttr.json'
    save_report_json(result, out_path)
    assert load_report_json(out_path) == result


def test_t06_repeat_failure():
    # T-06: Same asset and cause code 20 days apart -> repeat listed
    day1 = datetime(2026, 11, 1, 10, 0, tzinfo=timezone.utc)
    day21 = day1 + timedelta(days=20)
    day60 = day21 + timedelta(days=39)

    wos = [
        WorkOrder('WO-1', 'R1', 'AST-1', status='closed', closed_at=day1),
        WorkOrder('WO-2', 'R2', 'AST-1', status='closed', closed_at=day21),
        WorkOrder('WO-3', 'R3', 'AST-2', status='closed', closed_at=day1),
        WorkOrder('WO-4', 'R4', 'AST-2', status='closed', closed_at=day60),
    ]
    records = [
        RepairRecord('WO-1', 'OVERHEAT', 'Cleaned fan', 30, 't1'),
        RepairRecord('WO-2', 'OVERHEAT', 'Replaced fan', 45, 't1'),
        RepairRecord('WO-3', 'LEAK', 'Tightened seal', 20, 't1'),
        RepairRecord('WO-4', 'LEAK', 'Replaced hose', 40, 't1'),
    ]
    repeats = find_repeat_failures(wos, records)
    assert repeats == [{'asset_id': 'AST-1', 'cause_code': 'OVERHEAT', 'wo_ids': ['WO-1', 'WO-2']}]


def test_t07_sla_notification():
    # T-07: P1 request not started after 30 minutes -> supervisor notified
    created = datetime(2026, 12, 3, 9, 0, tzinfo=timezone.utc)
    wo = WorkOrder('WO-P1', 'R1', 'AST-1', status='new', priority='P1', created_at=created)

    alerts = check_p1_sla([wo], now=created + timedelta(minutes=31))
    assert len(alerts) == 1
    assert alerts[0]['level'] == 'initial'
    assert wo.supervisor_notified is True

    fake_resp = Mock()
    with patch('sla.monitor.requests.post', return_value=fake_resp) as mock_post:
        assert send_supervisor_alert('WO-P1', 'Alert') is True
    mock_post.assert_called_once()

    with patch('sla.monitor.requests.post', side_effect=requests.exceptions.Timeout):
        assert send_supervisor_alert('WO-P1', 'Alert') is False


def test_t08_parts_consumption():
    # T-08: Two parts issued on a work order -> stock reduced and cost charged
    wo = WorkOrder('WO-1', 'R1', 'AST-1', status='in_progress', priority='P2')
    request_parts(wo)
    assert wo.status == 'waiting_parts'

    part_a = SparePart('PART-A', stock_qty=10, unit_cost=25.0)
    part_b = SparePart('PART-B', stock_qty=5, unit_cost=40.0)

    issue_part(1, wo, part_a, qty=2)
    issue_part(2, wo, part_b, qty=1)
    receive_parts(wo)

    assert part_a.stock_qty == 8
    assert part_b.stock_qty == 4
    assert wo.parts_cost == 90.0
    assert wo.status == 'in_progress'

    with pytest.raises(PartStockError):
        issue_part(3, wo, part_b, qty=10)


def test_seed_data():
    assets = seed_assets()
    techs = seed_technicians()
    history = list(generate_breakdowns(assets))
    assert len(assets) == 40
    assert len(techs) == 12
    assert len(history) == 300

# End of tests/test_maintenance.py: Contains 11 pytest test functions.
