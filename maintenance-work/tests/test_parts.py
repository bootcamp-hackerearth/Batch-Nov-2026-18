import pytest

from workorders.parts import add_spare_stock


def test_add_new_spare_part_with_unit_cost():
    stock = {}
    unit_costs = {}

    quantity = add_spare_stock(stock, unit_costs, "MOTOR-BEARING", 5, 500.0)

    assert quantity == 5
    assert stock["MOTOR-BEARING"] == 5
    assert unit_costs["MOTOR-BEARING"] == 500.0


def test_add_existing_spare_part_without_changing_unit_cost():
    stock = {"MOTOR-BEARING": 5}
    unit_costs = {"MOTOR-BEARING": 500.0}

    quantity = add_spare_stock(
        stock, unit_costs, "MOTOR-BEARING", 3
    )

    assert quantity == 8
    assert unit_costs["MOTOR-BEARING"] == 500.0


def test_add_existing_spare_part_with_updated_unit_cost():
    stock = {"MOTOR-BEARING": 5}
    unit_costs = {"MOTOR-BEARING": 500.0}

    add_spare_stock(stock, unit_costs, "MOTOR-BEARING", 3, 700.0)

    assert stock["MOTOR-BEARING"] == 8
    assert unit_costs["MOTOR-BEARING"] == 700.0


def test_add_spare_part_rejects_negative_unit_cost():
    with pytest.raises(ValueError, match="Unit cost cannot be negative"):
        add_spare_stock({}, {}, "MOTOR-BEARING", 2, -1.0)
