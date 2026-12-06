import pytest

from models import PartIssue
from workorders.parts import consume_parts


def make_part(part_no="PART-001", qty=1, unit_cost=10.0):
    return PartIssue(1, "WO-001", part_no, qty, unit_cost)


def test_t08_consume_parts_reduces_stock():
    stock = {"PART-001": 5}

    result = consume_parts(stock, [make_part(qty=2)])

    assert result is stock
    assert stock == {"PART-001": 3}


def test_consume_parts_handles_multiple_parts():
    stock = {"PART-001": 5, "PART-002": 4}
    parts = [make_part("PART-001", 2), make_part("PART-002", 3)]

    consume_parts(stock, parts)

    assert stock == {"PART-001": 3, "PART-002": 1}


def test_consume_parts_with_no_parts_leaves_stock_unchanged():
    stock = {"PART-001": 5}

    consume_parts(stock, [])

    assert stock == {"PART-001": 5}


@pytest.mark.parametrize("qty", [0, -1])
def test_consume_parts_rejects_non_positive_quantity(qty):
    with pytest.raises(ValueError):
        consume_parts({"PART-001": 5}, [make_part(qty=qty)])


def test_consume_parts_rejects_insufficient_stock_without_changes():
    stock = {"PART-001": 1}

    with pytest.raises(ValueError):
        consume_parts(stock, [make_part(qty=2)])

    assert stock == {"PART-001": 1}


def test_consume_parts_rejects_unknown_part():
    with pytest.raises(ValueError):
        consume_parts({}, [make_part(qty=1)])


def test_consume_parts_aggregates_duplicate_entries():
    stock = {"PART-001": 5}
    parts = [make_part("PART-001", 2), make_part("PART-001", 3)]

    consume_parts(stock, parts)

    assert stock == {"PART-001": 0}


def test_consume_parts_rejects_combined_duplicate_quantity():
    stock = {"PART-001": 5}
    parts = [make_part("PART-001", 3), make_part("PART-001", 3)]

    with pytest.raises(ValueError):
        consume_parts(stock, parts)

    assert stock == {"PART-001": 5}


def test_t08_parts_record_cost_against_work_order():
    parts = [
        make_part("PART-001", 2, 10.0),
        make_part("PART-002", 3, 2.5),
    ]

    assert all(part.wo_id == "WO-001" for part in parts)
    assert sum(part.qty * part.unit_cost for part in parts) == 27.5
