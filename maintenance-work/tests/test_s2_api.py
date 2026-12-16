"""Tests for S2-T12, S2-T15, S2-T18 Flask API endpoints."""

from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from api import create_app
from db_models import AssetModel, TechnicianModel


@pytest.fixture
def client():
    app = create_app('sqlite:///:memory:')
    Session = app.extensions['session_factory']
    with Session() as db:
        db.add_all([
            AssetModel(asset_id='AST-1', zone='Zone-A', criticality='B', energy_types=['electrical'], cause_codes=['SHORT']),
            AssetModel(asset_id='AST-2', zone='Zone-B', criticality='C', energy_types=[], cause_codes=['WEAR']),
            TechnicianModel(tech_id='TECH-1', skills=['mechanical', 'electrical'], zone='Zone-A', shift='A'),
        ])
        db.commit()
    return app.test_client()


def test_s2_t12_breakdown_and_work_order_list(client):
    assert client.get('/health').get_json() == {'status': 'ok'}

    bad = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'x' * 501,
        'safety_impact': 'minor', 'production_impact': 'none',
    })
    assert bad.status_code == 422

    bad_impact = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'Spark',
        'safety_impact': 'invalid', 'production_impact': 'none',
    })
    assert bad_impact.status_code == 422

    res = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'Breaker trip',
        'safety_impact': 'major', 'production_impact': 'none',
    })
    body = res.get_json()
    assert res.status_code == 201 and body['priority'] == 'P1' and 'wo_id' in body

    listed = client.get('/api/v1/work-orders?status=new&priority=P1')
    assert listed.status_code == 200 and len(listed.get_json()) == 1


def test_s2_t15_assign_and_start_loto(client):
    created = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'Wire fault',
        'safety_impact': 'none', 'production_impact': 'none', 'skill_required': 'hydraulic',
    }).get_json()
    assert client.post(f"/api/v1/work-orders/{created['wo_id']}/assign", json={}).status_code == 409

    wo2 = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'Motor hum',
        'safety_impact': 'minor', 'production_impact': 'partial', 'skill_required': 'electrical',
    }).get_json()
    assigned = client.post(f"/api/v1/work-orders/{wo2['wo_id']}/assign", json={})
    assert assigned.status_code == 200 and assigned.get_json()['technician_id'] == 'TECH-1'

    no_loto = client.post(f"/api/v1/work-orders/{wo2['wo_id']}/start", json={'lock_out_confirmed': False})
    assert no_loto.status_code == 422

    started = client.post(
        f"/api/v1/work-orders/{wo2['wo_id']}/start",
        json={'lock_out_confirmed': True, 'lock_number': 'LOTO-42'},
    )
    assert started.status_code == 200 and started.get_json() == {'status': 'in_progress'}


def test_s2_t18_parts_and_complete(client):
    wo = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-2', 'reported_by': 'op2', 'symptom': 'Belt loose',
        'safety_impact': 'none', 'production_impact': 'none',
    }).get_json()
    wo_id = wo['wo_id']

    # Cannot complete before in_progress -> 409
    assert client.post(f'/api/v1/work-orders/{wo_id}/complete', json={'action_taken': 'Done'}).status_code == 409

    client.post(f'/api/v1/work-orders/{wo_id}/assign', json={'tech_id': 'TECH-1'})
    client.post(f'/api/v1/work-orders/{wo_id}/start', json={'lock_out_confirmed': False})

    assert client.post(f'/api/v1/work-orders/{wo_id}/parts', json={'part_no': 'BLT-1', 'qty': 0, 'unit_cost': 10}).status_code == 422
    part_res = client.post(f'/api/v1/work-orders/{wo_id}/parts', json={'part_no': 'BLT-1', 'qty': 2, 'unit_cost': 28.5})
    assert part_res.status_code == 201 and part_res.get_json()['part_issue_id'] >= 1

    comp = client.post(f'/api/v1/work-orders/{wo_id}/complete', json={'action_taken': 'Replaced belt'})
    assert comp.status_code == 200 and comp.get_json() == {'status': 'completed'}



def _run_wo_to_completed(client, asset_id: str = 'AST-1', safety: str = 'minor', prod: str = 'partial', skill: str = 'electrical') -> str:
    created = client.post('/api/v1/breakdowns', json={
        'asset_id': asset_id, 'reported_by': 'op1', 'symptom': 'Machine fault',
        'safety_impact': safety, 'production_impact': prod, 'skill_required': skill,
    })
    assert created.status_code == 201
    wo_id = created.get_json()['wo_id']
    assert client.post(f'/api/v1/work-orders/{wo_id}/assign', json={'tech_id': 'TECH-1'}).status_code == 200
    assert client.post(f'/api/v1/work-orders/{wo_id}/start', json={'lock_out_confirmed': True, 'lock_number': 'LOTO-1'}).status_code == 200
    assert client.post(f'/api/v1/work-orders/{wo_id}/complete', json={'action_taken': 'Replaced component'}).status_code == 200
    return wo_id


def test_s2_t21_close_guards_and_mttr_report(client):
    from datetime import datetime, timezone

    assert client.post('/api/v1/work-orders/unknown-id/close', json={'cause_code': 'SHORT', 'downtime_min': 10}).status_code == 404
    wo_id = _run_wo_to_completed(client, asset_id='AST-1', safety='minor', prod='partial')
    assert client.post(f'/api/v1/work-orders/{wo_id}/close', json={'cause_code': 'SHORT'}).status_code == 400
    assert client.post(f'/api/v1/work-orders/{wo_id}/close', json={'cause_code': 'BAD', 'downtime_min': 30, 'root_cause_text': 'Arc'}).status_code == 422
    assert client.post(f'/api/v1/work-orders/{wo_id}/close', json={'cause_code': 'SHORT', 'downtime_min': 30}).status_code == 422
    assert client.post(f'/api/v1/work-orders/{wo_id}/close', json={'cause_code': 'SHORT', 'downtime_min': 30, 'root_cause_text': 'Loose lug'}).status_code == 200
    assert client.post(f'/api/v1/work-orders/{wo_id}/close', json={'cause_code': 'SHORT', 'downtime_min': 30, 'root_cause_text': 'Again'}).status_code == 409

    for mins in (90, 60):
        wid = _run_wo_to_completed(client, asset_id='AST-1', safety='minor', prod='partial')
        assert client.post(f'/api/v1/work-orders/{wid}/close', json={'cause_code': 'SHORT', 'downtime_min': mins, 'root_cause_text': 'Wear'}).status_code == 200

    res = client.get('/api/v1/reports/mttr')
    assert res.status_code == 200 and res.get_json() == {'mttr_min': 60.0, 'count': 3}
    today = datetime.now(timezone.utc).date().isoformat()
    assert client.get(f'/api/v1/reports/mttr?from={today}&to={today}').get_json() == {'mttr_min': 60.0, 'count': 3}
    assert client.get('/api/v1/reports/mttr?from=bad-date').status_code == 400


def test_s2_t24_repeats_and_t01_t02_via_api(client):
    from datetime import datetime, timedelta, timezone
    from db_models import TechnicianModel, WorkOrderModel

    # T-01: Priority matrix via POST /api/v1/breakdowns
    for asset_id, safety, prod, expected in [
        ('AST-1', 'major', 'none', 'P1'),
        ('AST-1', 'minor', 'partial', 'P2'),
        ('AST-2', 'none', 'none', 'P3'),
    ]:
        res = client.post('/api/v1/breakdowns', json={
            'asset_id': asset_id, 'reported_by': 'op1', 'symptom': 'Matrix check',
            'safety_impact': safety, 'production_impact': prod,
        })
        assert res.status_code == 201 and res.get_json()['priority'] == expected

    # T-02: Dispatch picks qualified Zone-A Shift-A technician over Zone-B Shift-B
    Session = client.application.extensions['session_factory']
    with Session() as db:
        db.add(TechnicianModel(tech_id='TECH-2', skills=['electrical'], zone='Zone-B', shift='B'))
        db.commit()
    wo_disp = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'Panel hum',
        'safety_impact': 'none', 'production_impact': 'partial', 'skill_required': 'electrical',
    }).get_json()['wo_id']
    assigned = client.post(f'/api/v1/work-orders/{wo_disp}/assign', json={'current_shift': 'A'})
    assert assigned.status_code == 200 and assigned.get_json()['technician_id'] == 'TECH-1'

    # S2-T24: GET /api/v1/reports/repeats?days=30 flags 20-day repeat and excludes 40-day pair
    base = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)
    same_cause_wos = [_run_wo_to_completed(client, asset_id='AST-1', safety='minor', prod='partial') for _ in range(2)]
    old_cause_wos = [_run_wo_to_completed(client, asset_id='AST-2', safety='none', prod='none', skill='mechanical') for _ in range(2)]
    for wid in same_cause_wos:
        assert client.post(f'/api/v1/work-orders/{wid}/close', json={'cause_code': 'SHORT', 'downtime_min': 30, 'root_cause_text': 'Loose lug'}).status_code == 200
    for wid in old_cause_wos:
        assert client.post(f'/api/v1/work-orders/{wid}/close', json={'cause_code': 'WEAR', 'downtime_min': 20}).status_code == 200

    with Session() as db:
        db.get(WorkOrderModel, same_cause_wos[0]).closed_at = base
        db.get(WorkOrderModel, same_cause_wos[1]).closed_at = base + timedelta(days=20)
        db.get(WorkOrderModel, old_cause_wos[0]).closed_at = base
        db.get(WorkOrderModel, old_cause_wos[1]).closed_at = base + timedelta(days=40)
        db.commit()

    repeats = client.get('/api/v1/reports/repeats?days=30')
    assert repeats.status_code == 200
    assert repeats.get_json() == [{'asset_id': 'AST-1', 'cause_code': 'SHORT', 'wo_ids': same_cause_wos}]
    assert client.get('/api/v1/reports/repeats?days=0').status_code == 400
