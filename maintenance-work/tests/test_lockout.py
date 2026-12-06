
from workorders.lockout import (
    ElectricalEquipment,
    MechanicalEquipment,
    HydraulicEquipment,
    confirm_lockout
)


class TestWorkOrder:
    lock_out_confirmed = False
    lock_number = None


def test_electrical_lockout():
    equipment = ElectricalEquipment(None)
    wo = TestWorkOrder()

    assert confirm_lockout(equipment, wo, "LOTO001") is True
    assert wo.lock_out_confirmed is True


def test_mechanical_lockout():
    equipment = MechanicalEquipment(None)
    wo = TestWorkOrder()

    assert confirm_lockout(equipment, wo, "LOTO002") is True


def test_hydraulic_lockout():
    equipment = HydraulicEquipment(None)
    wo = TestWorkOrder()

    assert confirm_lockout(equipment, wo, "LOTO003") is True


def test_lock_number_required():
    equipment = ElectricalEquipment(None)
    wo = TestWorkOrder()

    assert confirm_lockout(equipment, wo, None) is False
