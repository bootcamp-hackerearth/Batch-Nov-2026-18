
from models import WorkOrder, Technician


def test_work_order_table_name():
    assert WorkOrder.__tablename__ == "work_order"


def test_technician_table_name():
    assert Technician.__tablename__ == "technician"


def test_work_order_primary_key():
    assert WorkOrder.__table__.c.wo_id.primary_key


def test_technician_primary_key():
    assert Technician.__table__.c.tech_id.primary_key


def test_work_order_request_foreign_key():
    foreign_keys = WorkOrder.__table__.c.request_id.foreign_keys

    assert next(iter(foreign_keys)).target_fullname == "breakdown_request.request_id"


def test_work_order_asset_foreign_key():
    foreign_keys = WorkOrder.__table__.c.asset_id.foreign_keys

    assert next(iter(foreign_keys)).target_fullname == "asset.asset_id"


def test_work_order_status_constraint():
    constraints = WorkOrder.__table__.constraints

    assert any(
        constraint.name == "check_work_order_status"
        for constraint in constraints
    )


def test_technician_shift_constraint():
    constraints = Technician.__table__.constraints

    assert any(
        constraint.name == "check_technician_shift"
        for constraint in constraints
    )
