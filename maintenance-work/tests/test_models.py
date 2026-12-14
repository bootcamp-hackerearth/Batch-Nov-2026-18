
from models import Asset, BreakdownRequest


def test_asset_table_name():
    assert Asset.__tablename__ == "asset"


def test_breakdown_request_table_name():
    assert BreakdownRequest.__tablename__ == "breakdown_request"


def test_asset_primary_key():
    assert Asset.__table__.c.asset_id.primary_key


def test_breakdown_request_primary_key():
    assert BreakdownRequest.__table__.c.request_id.primary_key


def test_asset_foreign_key():
    foreign_keys = BreakdownRequest.__table__.c.asset_id.foreign_keys

    assert next(iter(foreign_keys)).target_fullname == "asset.asset_id"
