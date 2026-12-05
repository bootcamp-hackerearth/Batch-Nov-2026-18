from intake.priority import calculate_priority
from workorders.work_order import WorkOrder


def test_major_safety_impact():
    assert calculate_priority("major", "none", "B") == "P1"


def test_production_line_down():
    assert calculate_priority("none", "line_down", "B") == "P1"


def test_minor_safety_impact():
    assert calculate_priority("minor", "none", "B") == "P2"


def test_critical_asset():
    assert calculate_priority("none", "none", "A") == "P2"


def test_normal_asset():
    assert calculate_priority("none", "none", "B") == "P3"


def create_work_order():
    return WorkOrder(
        "WO001",
        "BR001",
        "ASSET001",
        "assigned",
        "electrical",
        "TECH001",
        False,
        None,
        None,
        None,
        None,
        None,
        priority="P2"
    )


def test_update_priority_before_closure():
    wo = create_work_order()

    result = wo.update_priority("P1")

    assert result is True
    assert wo.priority == "P1"


def test_cannot_update_priority_after_closure():
    wo = create_work_order()
    wo.status = "closed"

    try:
        wo.update_priority("P1")
        assert False, "Priority should not change after closure."
    except ValueError:
        assert wo.priority == "P2"


def test_invalid_priority():
    wo = create_work_order()

    try:
        wo.update_priority("P5")
        assert False, "Invalid priority should be rejected."
    except ValueError:
        assert wo.priority == "P2"    