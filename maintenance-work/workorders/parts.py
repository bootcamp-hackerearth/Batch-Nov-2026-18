from errors import PartStockError, ValidationError
from models import PartIssue
from workorders.lifecycle import require_status, transition_status


def request_parts(work_order):
    """Pause work order while waiting for spare parts (F-03)."""
    return transition_status(work_order, "waiting_parts")


def receive_parts(work_order):
    """Resume work order once spare parts arrive (F-03)."""
    return transition_status(work_order, "in_progress")


def _validate_part_issue(part, qty):
    """Validate requested quantity, unit cost, and available inventory stock."""
    if qty < 1:
        raise ValidationError("part qty must be 1 or more", rule_id="F-06")
    if part.unit_cost < 0:
        raise ValidationError("unit_cost must be 0 or more", rule_id="F-06")
    if part.stock_qty < qty:
        raise PartStockError(
            f"not enough stock for {part.part_no}: requested {qty}, available {part.stock_qty}",
            rule_id="F-06",
        )


@require_status({"in_progress", "waiting_parts"}, "F-06")
def issue_part(issue_id, work_order, part, qty):
    """Issue spare parts to an active work order, reducing stock and charging cost (F-06)."""
    _validate_part_issue(part, qty)

    part.stock_qty -= qty
    updated_cost = work_order.parts_cost + qty * part.unit_cost
    work_order.parts_cost = round(updated_cost, 2)

    return PartIssue(
        id=issue_id,
        wo_id=work_order.wo_id,
        part_no=part.part_no,
        qty=qty,
        unit_cost=part.unit_cost,
    )