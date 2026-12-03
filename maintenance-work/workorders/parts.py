from errors import PartStockError, ValidationError
from models import PartIssue, SparePart, WorkOrder
from workorders.lifecycle import transition_status


def request_parts(work_order: WorkOrder) -> WorkOrder:
    """Pause work order while waiting for spare parts (F-03)."""
    return transition_status(work_order, 'waiting_parts')


def receive_parts(work_order: WorkOrder) -> WorkOrder:
    """Resume work order once spare parts arrive (F-03)."""
    return transition_status(work_order, 'in_progress')


def issue_part(
    issue_id: int,
    work_order: WorkOrder,
    part: SparePart,
    qty: int,
) -> PartIssue:
    """Issue spare parts to a work order, reducing stock and charging cost (F-06)."""
    if qty < 1:
        raise ValidationError('part qty must be 1 or more', rule_id='F-06')
    if part.stock_qty < qty:
        raise PartStockError(
            f'not enough stock for {part.part_no}: requested {qty}, available {part.stock_qty}',
            rule_id='F-06',
        )

    part.stock_qty -= qty
    work_order.parts_cost += round(qty * part.unit_cost, 2)
    return PartIssue(
        id=issue_id,
        wo_id=work_order.wo_id,
        part_no=part.part_no,
        qty=qty,
        unit_cost=part.unit_cost,
    )
