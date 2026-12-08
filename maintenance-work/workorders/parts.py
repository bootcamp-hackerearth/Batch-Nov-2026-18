from dataclasses import dataclass


@dataclass
class PartIssue:
    id: int
    wo_id: str
    part_no: str
    qty: int
    unit_cost: float


def issue_part(
    stock: dict[str, int],
    part_issues: list[PartIssue],
    wo_id: str,
    part_no: str,
    qty: int,
    unit_cost: float
) -> PartIssue:

    if not wo_id.strip():
        raise ValueError("Work Order ID is required")

    if not part_no.strip():
        raise ValueError("Part Number is required")

    if type(qty) is not int or qty < 1:
        raise ValueError("Quantity must be a positive integer")

    if unit_cost < 0:
        raise ValueError("Unit cost cannot be negative")

    if stock.get(part_no, 0) < qty:
        raise ValueError("Insufficient spare stock")

    part_issue = PartIssue(
        id=len(part_issues) + 1,
        wo_id=wo_id,
        part_no=part_no,
        qty=qty,
        unit_cost=unit_cost
    )

    stock[part_no] -= qty
    part_issues.append(part_issue)

    return part_issue


def work_order_parts_cost(
    part_issues: list[PartIssue],
    wo_id: str
) -> float:

    total_cost = 0.0

    for part in part_issues:
        if part.wo_id == wo_id:
            total_cost += part.qty * part.unit_cost

    return total_cost

def request_work_order_parts(
    stock, part_issues, work_order, part_no, qty, unit_cost
):
    """Issue spare parts and move the work order to waiting_parts."""
    part_issue = issue_part(
        stock, part_issues, work_order.wo_id, part_no, qty, unit_cost
    )
    if work_order.status == "in_progress":
        work_order.request_parts()
    return part_issue


def add_spare_stock(stock, unit_costs, part_no, qty, unit_cost=None):
    """Add spare stock and update its unit cost only when a cost is supplied."""
    if not part_no or not part_no.strip():
        raise ValueError("Part Number is required")
    if type(qty) is not int or qty <= 0:
        raise ValueError("Quantity must be a positive integer")
    if unit_cost is not None and unit_cost < 0:
        raise ValueError("Unit cost cannot be negative")

    stock[part_no] = stock.get(part_no, 0) + qty
    if unit_cost is not None:
        unit_costs[part_no] = unit_cost
    return stock[part_no]


def normalize_part_number(part_no: str) -> str:
    """Normalize a part number for matching user input to stock records."""
    return "".join(character for character in part_no.upper() if character.isalnum())


def resolve_part_number(part_no: str, stock: dict[str, int]) -> str:
    """Return the stored part number matching the supplied input."""
    normalized = normalize_part_number(part_no)
    for existing_part in stock:
        if normalize_part_number(existing_part) == normalized:
            return existing_part
    return part_no.strip().upper().replace(" ", "-")
