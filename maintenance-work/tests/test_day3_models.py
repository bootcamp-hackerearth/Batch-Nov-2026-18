from models import RepairRecord, PartIssue


def test_repair_record_table_name():
    assert RepairRecord.__tablename__ == "repair_record"


def test_part_issue_table_name():
    assert PartIssue.__tablename__ == "part_issue"


def test_repair_record_primary_key():
    assert RepairRecord.__table__.c.wo_id.primary_key


def test_part_issue_primary_key():
    assert PartIssue.__table__.c.id.primary_key


def test_repair_record_foreign_key():
    foreign_keys = RepairRecord.__table__.c.wo_id.foreign_keys
    assert next(iter(foreign_keys)).target_fullname == "work_order.wo_id"


def test_part_issue_foreign_key():
    foreign_keys = PartIssue.__table__.c.wo_id.foreign_keys
    assert next(iter(foreign_keys)).target_fullname == "work_order.wo_id"


def test_repair_record_downtime_constraint():
    constraints = RepairRecord.__table__.constraints
    assert any(
        constraint.name == "check_repair_downtime"
        for constraint in constraints
    )