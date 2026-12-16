from models import WorkOrder


def complete_work(db, wo_id: str, action_taken: str):
    work_order = db.get(WorkOrder, wo_id)

    if work_order is None:
        raise LookupError("Work order not found")

    if work_order.status != "in_progress":
        raise ValueError("Work order is not in progress")

    if not action_taken or not action_taken.strip():
        raise ValueError("Action taken is required")

    try:
        work_order.status = "completed"
        db.commit()
        db.refresh(work_order)
    except Exception:
        db.rollback()
        raise

    return {"status": "completed"}