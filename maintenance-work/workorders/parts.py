# workorders/parts.py: Manages spare parts requests, stock issuance, and receipt on WorkOrders.
# Deducts SparePart stock_qty and accumulates parts_cost on the WorkOrder.
from errors import PartStockError, ValidationError
from models import PartIssue
from workorders.lifecycle import require_status, transition_status


def request_parts(work_order):
    """Pause work order while waiting for spare parts (F-03)."""
    return transition_status(work_order, 'waiting_parts')


def receive_parts(work_order):
    """Resume work order once spare parts arrive (F-03)."""
    return transition_status(work_order, 'in_progress')


@require_status({'in_progress', 'waiting_parts'}, 'F-06')
def issue_part(issue_id, work_order, part, qty):
    """Issue spare parts to an active work order, reducing stock and charging cost (F-06)."""
    if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1:
        raise ValidationError('part qty must be a whole integer of 1 or more', rule_id='F-06')
    if part.unit_cost < 0:
        raise ValidationError('unit_cost must be 0 or more', rule_id='F-06')
    if part.stock_qty < qty:
        raise PartStockError(
            f'not enough stock for {part.part_no}: requested {qty}, available {part.stock_qty}',
            rule_id='F-06',
        )

    part.stock_qty = part.stock_qty - qty
    work_order.parts_cost = round(work_order.parts_cost + qty * part.unit_cost, 2)
    return PartIssue(
        id=issue_id,
        wo_id=work_order.wo_id,
        part_no=part.part_no,
        qty=qty,
        unit_cost=part.unit_cost,
    )

# End of workorders/parts.py: Exports request_parts(), issue_part(), and receive_parts() returning WorkOrder.
