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