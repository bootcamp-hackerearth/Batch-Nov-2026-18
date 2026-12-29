"""Tests for S2-T12, S2-T15, S2-T18 Flask API endpoints."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import sys
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from api import create_app
from db_models import (
    AssetModel,
    BreakdownRequestModel,
    PartIssueModel,
    SpareStockModel,
    TechnicianModel,
    WorkOrderModel,
)
from models import WorkOrder
from sla.monitor import check_p1_sla


@pytest.fixture
def app():
    flask_app = create_app('sqlite:///:memory:')
    Session = flask_app.extensions['session_factory']
    with Session() as db:
        db.add_all([
            AssetModel(
                asset_id='AST-1', zone='Zone-A', criticality='B', asset_class='pump',
                energy_types=['electrical'], cause_codes=['SHORT', 'OVERHEAT'],
            ),
            AssetModel(
                asset_id='AST-2', zone='Zone-B', criticality='C', asset_class='conveyor',
                energy_types=[], cause_codes=['WEAR', 'ALIGN'],
            ),
            TechnicianModel(tech_id='TECH-1', skills=['mechanical', 'electrical'], zone='Zone-A', shift='A'),
            SpareStockModel(part_no='BLT-1', stock_qty=10, unit_cost=Decimal('28.50')),
            SpareStockModel(part_no='FUSE-10A', stock_qty=5, unit_cost=Decimal('12.50')),
            SpareStockModel(part_no='BRG-204', stock_qty=15, unit_cost=Decimal('45.50')),
        ])
        db.commit()
    return flask_app


@pytest.fixture
def client(app):
    return app.test_client()


def _run_wo_to_completed(
    client,
    asset_id: str = 'AST-1',
    safety: str = 'minor',
    prod: str = 'partial',
    skill: str = 'electrical',
    action: str = 'Replaced faulty component',
) -> str:
    created = client.post('/api/v1/breakdowns', json={
        'asset_id': asset_id,
        'reported_by': 'op1',
        'symptom': 'Machine fault',
        'safety_impact': safety,
        'production_impact': prod,
        'skill_required': skill,
    })
    assert created.status_code == 201
    wo_id = created.get_json()['wo_id']
    assert client.post(f'/api/v1/work-orders/{wo_id}/assign', json={'tech_id': 'TECH-1'}).status_code == 200
    assert client.post(
        f'/api/v1/work-orders/{wo_id}/start',
        json={'lock_out_confirmed': True, 'lock_number': 'LOTO-1'},
    ).status_code == 200
    assert client.post(f'/api/v1/work-orders/{wo_id}/complete', json={'action_taken': action}).status_code == 200
    return wo_id


def test_s2_t12_breakdown_and_work_order_list(client):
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


def test_t01_priority_matrix_via_api(client):
    cases = [
        ('AST-1', 'major', 'none', 'P1'),
        ('AST-1', 'minor', 'partial', 'P2'),
        ('AST-2', 'none', 'none', 'P3'),
    ]
    for asset_id, safety, prod, expected in cases:
        res = client.post('/api/v1/breakdowns', json={
            'asset_id': asset_id, 'reported_by': 'op1', 'symptom': 'Check matrix',
            'safety_impact': safety, 'production_impact': prod,
        })
        assert res.status_code == 201
        assert res.get_json()['priority'] == expected


def test_t02_dispatch_via_api(app, client):
    Session = app.extensions['session_factory']
    with Session() as db:
        db.add(TechnicianModel(tech_id='TECH-2', skills=['electrical'], zone='Zone-B', shift='B'))
        db.commit()

    wo = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'Panel alarm',
        'safety_impact': 'none', 'production_impact': 'partial', 'skill_required': 'electrical',
    }).get_json()

    assigned = client.post(f"/api/v1/work-orders/{wo['wo_id']}/assign", json={'current_shift': 'A'})
    assert assigned.status_code == 200 and assigned.get_json()['technician_id'] == 'TECH-1'


def test_t03_loto_and_t08_parts_via_api(app, client):
    wo_id = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'Fuse blown',
        'safety_impact': 'minor', 'production_impact': 'partial', 'skill_required': 'electrical',
    }).get_json()['wo_id']
    client.post(f'/api/v1/work-orders/{wo_id}/assign', json={'tech_id': 'TECH-1'})

    assert client.post(f'/api/v1/work-orders/{wo_id}/start', json={'lock_out_confirmed': False}).status_code == 422
    assert client.post(
        f'/api/v1/work-orders/{wo_id}/start',
        json={'lock_out_confirmed': True, 'lock_number': 'LOTO-77'},
    ).status_code == 200

    res = client.post(
        f'/api/v1/work-orders/{wo_id}/parts',
        json={'part_no': 'FUSE-10A', 'qty': 3},
    )
    assert res.status_code == 201
    assert client.post(
        f'/api/v1/work-orders/{wo_id}/parts',
        json={'part_no': 'FUSE-10A', 'qty': 1, 'unit_cost': 99.0},
    ).status_code == 422
    assert client.post(
        f'/api/v1/work-orders/{wo_id}/parts',
        json={'part_no': 'FUSE-10A', 'qty': 10, 'unit_cost': 12.5},
    ).status_code == 422
    assert client.post(
        f'/api/v1/work-orders/{wo_id}/parts',
        json={'part_no': 'UNKNOWN-PART', 'qty': 1, 'unit_cost': 5.0},
    ).status_code == 422

    Session = app.extensions['session_factory']
    with Session() as db:
        part = db.get(PartIssueModel, res.get_json()['part_issue_id'])
        stock = db.get(SpareStockModel, 'FUSE-10A')
        assert part is not None and part.part_no == 'FUSE-10A' and part.qty == 3 and part.unit_cost == Decimal('12.50')
        assert stock is not None and stock.stock_qty == 2


def test_t04_close_guards_and_status_errors(client):
    wo_id = _run_wo_to_completed(client, asset_id='AST-1', safety='minor', prod='partial')

    # Missing cause_code / invalid downtime_min / bad cause_code / missing P2 root_cause
    assert client.post(f'/api/v1/work-orders/{wo_id}/close', json={'cause_code': 'SHORT'}).status_code == 400
    assert client.post(f'/api/v1/work-orders/{wo_id}/close', json={'cause_code': 'SHORT', 'downtime_min': True}).status_code == 422
    assert client.post(f'/api/v1/work-orders/{wo_id}/close', json={'cause_code': 'BAD', 'downtime_min': 30, 'root_cause_text': 'Arc'}).status_code == 422
    assert client.post(f'/api/v1/work-orders/{wo_id}/close', json={'cause_code': 'SHORT', 'downtime_min': 30}).status_code == 422

    ok = client.post(
        f'/api/v1/work-orders/{wo_id}/close',
        json={'cause_code': 'SHORT', 'downtime_min': 30, 'root_cause_text': 'Loose terminal'},
    )
    assert ok.status_code == 200 and ok.get_json() == {'status': 'closed'}
    assert client.post(
        f'/api/v1/work-orders/{wo_id}/close',
        json={'cause_code': 'SHORT', 'downtime_min': 30, 'root_cause_text': 'Again'},
    ).status_code == 409
    assert client.post('/api/v1/work-orders/unknown-id/close', json={'cause_code': 'SHORT', 'downtime_min': 10}).status_code == 404


def test_t05_mttr_report_and_filtering(app, client):
    for mins in (30, 90, 60):
        wo_id = _run_wo_to_completed(client, asset_id='AST-1', safety='minor', prod='partial')
        assert client.post(
            f'/api/v1/work-orders/{wo_id}/close',
            json={'cause_code': 'SHORT', 'downtime_min': mins, 'root_cause_text': 'Bearing overheat'},
        ).status_code == 200

    other_wo = _run_wo_to_completed(client, asset_id='AST-2', safety='none', prod='none', skill='mechanical')
    assert client.post(
        f'/api/v1/work-orders/{other_wo}/close',
        json={'cause_code': 'WEAR', 'downtime_min': 120},
    ).status_code == 200

    pump_mttr = client.get('/api/v1/reports/mttr?asset_class=pump')
    assert pump_mttr.status_code == 200 and pump_mttr.get_json() == {'mttr_min': 60.0, 'count': 3}

    today = datetime.now(timezone.utc).date().isoformat()
    filtered = client.get(f'/api/v1/reports/mttr?asset_class=pump&from={today}&to={today}')
    assert filtered.status_code == 200 and filtered.get_json() == {'mttr_min': 60.0, 'count': 3}
    assert client.get('/api/v1/reports/mttr?from=not-a-date').status_code == 400


def test_t06_repeat_failures_and_t07_sla_notification(app, client, monkeypatch):
    base = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)
    pump_wos = [_run_wo_to_completed(client, asset_id='AST-1', safety='minor', prod='partial') for _ in range(2)]
    conv_wos = [_run_wo_to_completed(client, asset_id='AST-2', safety='none', prod='none', skill='mechanical') for _ in range(2)]

    for wo_id in pump_wos:
        assert client.post(
            f'/api/v1/work-orders/{wo_id}/close',
            json={'cause_code': 'SHORT', 'downtime_min': 45, 'root_cause_text': 'Fault'},
        ).status_code == 200
    for wo_id in conv_wos:
        assert client.post(
            f'/api/v1/work-orders/{wo_id}/close',
            json={'cause_code': 'WEAR', 'downtime_min': 20},
        ).status_code == 200

    Session = app.extensions['session_factory']
    with Session() as db:
        db.get(WorkOrderModel, pump_wos[0]).closed_at = base
        db.get(WorkOrderModel, pump_wos[1]).closed_at = base + timedelta(days=20)
        db.get(WorkOrderModel, conv_wos[0]).closed_at = base
        db.get(WorkOrderModel, conv_wos[1]).closed_at = base + timedelta(days=40)
        db.commit()

    repeats = client.get('/api/v1/reports/repeats?days=30')
    assert repeats.status_code == 200
    assert repeats.get_json() == [{'asset_id': 'AST-1', 'cause_code': 'SHORT', 'wo_ids': pump_wos}]
    assert client.get('/api/v1/reports/repeats?days=0').status_code == 400

    # T-07: Open P1 work order unstarted after 35 minutes triggers supervisor SLA webhook alert
    p1 = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'Smoke from panel',
        'safety_impact': 'major', 'production_impact': 'none',
    }).get_json()
    with Session() as db:
        db_wo = db.get(WorkOrderModel, p1['wo_id'])
        db_req = db.get(BreakdownRequestModel, db_wo.request_id)
        domain_wo = WorkOrder(
            wo_id=db_wo.wo_id,
            request_id=db_wo.request_id,
            asset_id=db_wo.asset_id,
            priority=db_wo.priority,
            skill_required=db_wo.skill_required,
            due_by=db_wo.due_by,
            created_at=db_req.created_at,
        )

    mock_post = MagicMock()
    monkeypatch.setattr('sla.monitor.requests.post', mock_post)
    alerts = check_p1_sla([domain_wo], now=domain_wo.created_at + timedelta(minutes=35), notify_remote=True)
    assert len(alerts) == 1 and alerts[0]['level'] == 'initial' and domain_wo.supervisor_notified is True
    assert mock_post.called


def test_seed_database_loads_40_assets_and_12_techs(app):
    from scripts.seed import seed_database

    assets_n, techs_n = seed_database(app.extensions['session_factory'])
    assert assets_n == 40 and techs_n == 12
    Session = app.extensions['session_factory']
    with Session() as db:
        assert db.get(AssetModel, 'AST-001') is not None
        assert db.get(TechnicianModel, 'TECH-01') is not None
        assert db.get(SpareStockModel, 'PART-001') is not None
        assert db.get(SpareStockModel, 'BRG-204') is not None


def test_cors_header_on_api_routes(client):
    res = client.get('/api/v1/work-orders', headers={'Origin': 'http://localhost:5001'})
    assert res.status_code == 200
    assert res.headers.get('Access-Control-Allow-Origin') == 'http://localhost:5001'


def test_json_error_handlers_and_correlated_queries(app, client):
    from reports.repeats import query_latest_work_orders, query_overdue_assets

    r404 = client.get('/api/v1/unknown-endpoint')
    assert r404.status_code == 404 and 'error' in r404.get_json()

    r405 = client.delete('/api/v1/breakdowns')
    assert r405.status_code == 405 and 'error' in r405.get_json()

    res = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'Pump leak',
        'safety_impact': 'major', 'production_impact': 'none',
    })
    assert res.status_code == 201

    Session = app.extensions['session_factory']
    with Session() as db:
        latest = query_latest_work_orders(db)
        overdue = query_overdue_assets(db, now=datetime.now(timezone.utc) + timedelta(hours=1))
        assert len(latest) == 1 and latest[0]['asset_id'] == 'AST-1'
        assert overdue == [{'asset_id': 'AST-1', 'zone': 'Zone-A', 'criticality': 'B'}]


def test_bug_201_202_203_type_validation(client):
    # BUG-203: non-string / empty asset_id returns 422 instead of 500
    for bad_asset in ({'x': 1}, None, ''):
        res = client.post('/api/v1/breakdowns', json={
            'asset_id': bad_asset, 'reported_by': 'op1', 'symptom': 'Spark',
            'safety_impact': 'minor', 'production_impact': 'none',
        })
        assert res.status_code == 422

    # BUG-202: null (None) or non-string text fields return 422 instead of saving "None"
    bad_text = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': None, 'symptom': None,
        'safety_impact': 'minor', 'production_impact': 'none',
    })
    assert bad_text.status_code == 422

    wo_id = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'Overheat',
        'safety_impact': 'minor', 'production_impact': 'partial', 'skill_required': 'electrical',
    }).get_json()['wo_id']
    assert client.post(f'/api/v1/work-orders/{wo_id}/assign', json={'tech_id': 'TECH-1'}).status_code == 200

    # BUG-201: string "false" (or integer) for lock_out_confirmed must return 422, not coerce to True
    for bad_loto in ('false', 1):
        loto_res = client.post(f'/api/v1/work-orders/{wo_id}/start', json={
            'lock_out_confirmed': bad_loto, 'lock_number': 'LOTO-1',
        })
        assert loto_res.status_code == 422

    assert client.post(f'/api/v1/work-orders/{wo_id}/start', json={
        'lock_out_confirmed': True, 'lock_number': 'LOTO-1',
    }).status_code == 200

    # BUG-202 on parts, complete, and close endpoints
    assert client.post(f'/api/v1/work-orders/{wo_id}/parts', json={
        'part_no': None, 'qty': 1, 'unit_cost': 10,
    }).status_code == 422
    assert client.post(f'/api/v1/work-orders/{wo_id}/complete', json={'action_taken': None}).status_code == 422
    assert client.post(f'/api/v1/work-orders/{wo_id}/complete', json={'action_taken': 'Fixed'}).status_code == 200
    assert client.post(f'/api/v1/work-orders/{wo_id}/close', json={
        'cause_code': None, 'downtime_min': 20, 'root_cause_text': 'Loose bolt',
    }).status_code == 422

