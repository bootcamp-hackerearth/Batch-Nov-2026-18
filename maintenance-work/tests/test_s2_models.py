"""Tests for S2-T03, S2-T06, S2-T09: all 6 SQLAlchemy ORM models & MySQL DDL."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import sys

import pytest
from sqlalchemy.exc import IntegrityError

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from db import get_session_factory, init_db
from db_models import (
    AssetModel,
    BreakdownRequestModel,
    PartIssueModel,
    RepairRecordModel,
    SpareStockModel,
    TechnicianModel,
    WorkOrderModel,
)


@pytest.fixture
def session():
    engine = init_db('sqlite:///:memory:')
    Session = get_session_factory(engine)
    with Session() as db:
        yield db


def _seed_wo(session):
    asset = AssetModel(asset_id='AST-101', zone='Zone-A', criticality='A', asset_class='cnc',
                       energy_types=['electrical'], cause_codes=['MOTOR_FAIL'])
    tech = TechnicianModel(tech_id='TECH-1', skills=['electrical'], zone='Zone-A', shift='A')
    stock = SpareStockModel(part_no='BRG-204', stock_qty=10, unit_cost=Decimal('45.00'))
    req = BreakdownRequestModel(asset_id='AST-101', reported_by='op1', symptom='Motor trip',
                                safety_impact='minor', production_impact='partial', priority='P2')
    session.add_all([asset, tech, stock, req])
    session.flush()
    wo = WorkOrderModel(request_id=req.request_id, asset_id='AST-101', status='in_progress',
                        priority='P2', skill_required='electrical', technician_id='TECH-1',
                        due_by=datetime.now(timezone.utc) + timedelta(hours=2))
    session.add(wo)
    session.flush()
    return asset, tech, req, wo


def test_all_six_models_roundtrip_and_relationships(session):
    asset, _, req, wo = _seed_wo(session)
    part = PartIssueModel(wo_id=wo.wo_id, part_no='BRG-204', qty=2, unit_cost=Decimal('45.00'))
    repair = RepairRecordModel(wo_id=wo.wo_id, cause_code='MOTOR_FAIL', action_taken='Replaced coil',
                               downtime_min=30, root_cause_text='Overheated winding', closed_by='TECH-1')
    session.add_all([part, repair])
    session.commit()

    assert session.get(AssetModel, 'AST-101').to_dict()['energy_types'] == ['electrical']
    assert session.get(BreakdownRequestModel, req.request_id).to_dict()['priority'] == 'P2'
    saved_wo = session.get(WorkOrderModel, wo.wo_id)
    assert saved_wo is not None and saved_wo.repair_record.to_dict()['downtime_min'] == 30
    assert saved_wo.part_issues[0].to_dict()['unit_cost'] == 45.0
    assert saved_wo.technician.to_dict()['shift'] == 'A'
    assert session.get(SpareStockModel, 'BRG-204').to_dict() == {
        'part_no': 'BRG-204',
        'stock_qty': 10,
        'unit_cost': 45.0,
    }


@pytest.mark.parametrize('bad_factory', [
    lambda wo: BreakdownRequestModel(asset_id='MISSING', reported_by='op', symptom='Noise', safety_impact='none', production_impact='none', priority='P3'),
    lambda wo: AssetModel(asset_id='BAD', zone='Z', criticality='X', energy_types=[], cause_codes=[]),
    lambda wo: TechnicianModel(tech_id='T-BAD', skills=[], zone='Z', shift='D'),
    lambda wo: WorkOrderModel(request_id=wo.request_id, asset_id='AST-101', status='bad_state', skill_required='electrical', due_by=datetime.now(timezone.utc)),
    lambda wo: RepairRecordModel(wo_id=wo.wo_id, cause_code='X', action_taken='Y', downtime_min=-1, closed_by='T'),
    lambda wo: PartIssueModel(wo_id=wo.wo_id, part_no='BRG-204', qty=0, unit_cost=Decimal('10.00')),
    lambda wo: SpareStockModel(part_no='BAD-QTY', stock_qty=-1, unit_cost=Decimal('10.00')),
    lambda wo: SpareStockModel(part_no='BAD-COST', stock_qty=5, unit_cost=Decimal('-1.00')),
])
def test_constraints_and_fk_checks(session, bad_factory):
    _, _, _, wo = _seed_wo(session)
    session.commit()
    session.add(bad_factory(wo))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_on_delete_restrict_and_schema_sql(session):
    asset, _, _, _ = _seed_wo(session)
    session.commit()
    session.delete(asset)
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()

    sql = (ROOT / 'schema.sql').read_text(encoding='utf-8')
    for table in ('asset', 'breakdown_request', 'technician', 'work_order', 'repair_record', 'spare_stock', 'part_issue'):
        assert f'CREATE TABLE IF NOT EXISTS {table}' in sql
