from decimal import Decimal, InvalidOperation


def parse_part_issue(qty: object, unit_cost: object) -> tuple[int, Decimal]:
  if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1:
    raise ValueError("qty must be an integer >= 1")
  try:
    cost = Decimal(str(unit_cost if unit_cost is not None else "0.00"))
  except InvalidOperation as exc:
    raise ValueError("unit_cost must be a valid decimal") from exc
  if cost < 0:
    raise ValueError("unit_cost must be >= 0")
  return qty, cost