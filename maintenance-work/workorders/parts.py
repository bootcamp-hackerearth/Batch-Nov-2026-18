from models import PartIssue, WorkOrder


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

    part_issue = PartIssue(
        wo_id=wo_id,
        part_no=part_no,
        qty=qty,
        unit_cost=unit_cost
    )

    try:
        db.add(part_issue)
        db.commit()
        db.refresh(part_issue)

    except Exception:
        db.rollback()
        raise

    return {
        "part_issue_id": part_issue.id
    }