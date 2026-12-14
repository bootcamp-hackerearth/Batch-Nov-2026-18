"""Tests for S2-T12 Flask API endpoints."""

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
    assert client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'x' * 501,
        'safety_impact': 'minor', 'production_impact': 'none',
    }).status_code == 422

    res = client.post('/api/v1/breakdowns', json={
        'asset_id': 'AST-1', 'reported_by': 'op1', 'symptom': 'Breaker trip',
        'safety_impact': 'major', 'production_impact': 'none',
    })
    assert res.status_code == 201 and res.get_json()['priority'] == 'P1'
    listed = client.get('/api/v1/work-orders?status=new&priority=P1')
    assert listed.status_code == 200 and len(listed.get_json()) == 1
