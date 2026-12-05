
from workorders.technician import Technician


def load_technicians():
    technicians = [
        Technician("TECH001", ["electrical"], "Z1", "day", True),
        Technician("TECH002", ["mechanical"], "Z1", "day", False),
        Technician("TECH003", ["hydraulic"], "Z2", "night", True),
    ]

    open_work_orders = {
        "TECH001": 1,
        "TECH002": 0,
        "TECH003": 2
    }

    return technicians, open_work_orders


def load_parts_stock():
    return {
        "PART001": {"quantity": 10, "unit_cost": 500.0},
        "PART002": {"quantity": 20, "unit_cost": 250.0},
        "PART003": {"quantity": 5, "unit_cost": 1000.0}
    }


def get_current_shift():
    return "day"
