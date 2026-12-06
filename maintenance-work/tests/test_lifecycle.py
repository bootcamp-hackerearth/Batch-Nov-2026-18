
import pytest
from workorders.work_order import WorkOrder
from workorders.lifecycle import WorkOrderLifecycle, LockoutRequiredError


def create_work_order():
    return WorkOrder(
        "WO001", "BR001", "ASSET001", "new",
        "electrical", None, False,
        None, None, None, None, None,
        priority="P2"
    )


def test_assign_technician():
    wo = create_work_order()
    lifecycle = WorkOrderLifecycle(wo)

    assert lifecycle.assign("TECH001") is True
    assert wo.status == "assigned"


def test_start_without_lockout():
    wo = create_work_order()
    lifecycle = WorkOrderLifecycle(wo)
    lifecycle.assign("TECH001")

    with pytest.raises(LockoutRequiredError):
        lifecycle.start()


def test_complete_work_order():
    wo = create_work_order()
    lifecycle = WorkOrderLifecycle(wo)

    lifecycle.assign("TECH001")
    wo.lock_out_confirmed = True
    lifecycle.start()

    assert lifecycle.complete() is True
    assert wo.status == "completed"
