class Equipment:
    def __init__(self, asset):
        self.asset = asset

    def requires_lockout(self):
        return False


class ElectricalEquipment(Equipment):
    def requires_lockout(self):
        return True


class MechanicalEquipment(Equipment):
    def requires_lockout(self):
        return True


class HydraulicEquipment(Equipment):
    def requires_lockout(self):
        return True


class InstrumentationEquipment(Equipment):
    def requires_lockout(self):
        return True


def confirm_lockout(equipment, work_order, lock_number):

    if equipment.requires_lockout():
        if not lock_number:
            return False

        work_order.lock_out_confirmed = True
        work_order.lock_number = lock_number

    return True