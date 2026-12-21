from decimal import Decimal
import pytest
from workorders.parts import parse_part_issue


def test_parse_part_issue_valid():
  qty, cost = parse_part_issue(2, "15.50")
  assert qty == 2
  assert cost == Decimal("15.50")


@pytest.mark.parametrize("bad_qty", [0, -1, True, "2"])
def test_parse_part_issue_invalid_qty(bad_qty):
  with pytest.raises(ValueError):
    parse_part_issue(bad_qty, "10.00")