from models import PartIssue, WorkOrder, SpareStock


def issue_part(db, wo_id: str, part_no: str, qty: int, unit_cost: float):

    if qty < 1:
        raise ValueError("Quantity must be at least 1")

    if unit_cost < 0:
        raise ValueError("Unit cost cannot be negative")

    work_order = db.get(WorkOrder, wo_id)

    if work_order is None:
        raise LookupError("Work order not found")

    if work_order.status not in [
        "assigned",
        "in_progress",
        "waiting_parts"
    ]:
        raise ValueError(
            "Parts can only be issued for active work orders"
        )

    try:
        spare = db.query(SpareStock).filter(
            SpareStock.part_no == part_no
        ).with_for_update().first()

        if spare is None:
            raise LookupError("Spare part not found")

        if spare.stock_qty < qty:
            raise ValueError("Insufficient spare stock")

        # Reduce available stock
        spare.stock_qty -= qty

        # Record the issued part
        part_issue = PartIssue(
            wo_id=wo_id,
            part_no=part_no,
            qty=qty,
            unit_cost=spare.unit_cost
        )

        db.add(part_issue)
        db.flush()

        part_issue_id = part_issue.id

        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "part_issue_id": part_issue_id
    }