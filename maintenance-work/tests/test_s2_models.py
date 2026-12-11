"""Tests for S2-T03: asset and breakdown_request SQLAlchemy models & MySQL DDL."""

from pathlib import Path
import sys

import pytest
from sqlalchemy.exc import IntegrityError

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from db import get_session_factory, init_db
from db_models import AssetModel, BreakdownRequestModel


@pytest.fixture
def session():
    engine = init_db('sqlite:///:memory:')
    Session = get_session_factory(engine)
    with Session() as db:
        yield db


def test_asset_and_breakdown_request_roundtrip(session):
    asset = AssetModel(
        asset_id='AST-101',
        zone='Zone-A',
        criticality='A',
        asset_class='cnc',
        energy_types=['electrical', 'hydraulic'],
        cause_codes=['MOTOR_FAIL', 'OIL_LEAK'],
    )
    req = BreakdownRequestModel(
        asset_id='AST-101',
        reported_by='operator_1',
        symptom='Spindle motor overheating',
        safety_impact='minor',
        production_impact='partial',
        priority='P2',
    )
    session.add_all([asset, req])
    session.commit()

    saved = session.get(BreakdownRequestModel, req.request_id)
    assert saved is not None and saved.to_dict()['asset_id'] == 'AST-101'
    assert session.get(AssetModel, 'AST-101').to_dict()['energy_types'] == ['electrical', 'hydraulic']


def test_fk_restrict_and_check_constraints(session):
    asset = AssetModel(asset_id='AST-102', zone='Zone-B', criticality='B', energy_types=[], cause_codes=[])
    session.add(asset)
    session.commit()

    # Unknown asset_id fails FK check
    session.add(BreakdownRequestModel(
        asset_id='MISSING', reported_by='op', symptom='Noise',
        safety_impact='none', production_impact='none', priority='P3',
    ))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()

    # Invalid priority / criticality violates CHECK constraints
    session.add(AssetModel(asset_id='AST-BAD', zone='Zone-B', criticality='Z', energy_types=[], cause_codes=[]))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()

    # Deleting referenced asset is blocked by ON DELETE RESTRICT
    session.add(BreakdownRequestModel(
        asset_id='AST-102', reported_by='op', symptom='Leak',
        safety_impact='none', production_impact='none', priority='P3',
    ))
    session.commit()
    session.delete(asset)
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_schema_sql_contains_s2_t03_tables():
    sql = (ROOT / 'schema.sql').read_text(encoding='utf-8')
    assert 'CREATE TABLE IF NOT EXISTS asset' in sql
    assert 'CREATE TABLE IF NOT EXISTS breakdown_request' in sql
    assert 'FOREIGN KEY (asset_id) REFERENCES asset(asset_id) ON DELETE RESTRICT' in sql
