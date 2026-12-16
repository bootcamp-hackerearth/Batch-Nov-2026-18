
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from models import BreakdownRequest, WorkOrder


RESPONSE_TARGETS = {
    "P1": timedelta(minutes=30),
    "P2": timedelta(hours=2),
}


def check_sla(db, current_time=None):
    if current_time is None:
        current_time = datetime.now(timezone.utc)

    if current_time.tzinfo is None:
        current_time = current_time.replace(tzinfo=timezone.utc)

    query = (
        select(BreakdownRequest, WorkOrder)
        .join(
            WorkOrder,
            BreakdownRequest.request_id == WorkOrder.request_id
        )
        .where(
            BreakdownRequest.priority.in_(["P1", "P2"]),
            WorkOrder.started_at.is_(None),
            WorkOrder.status.in_(["new", "assigned"])
        )
    )

    records = db.execute(query).all()
    notifications = []

    for request, work_order in records:
        created_at = request.created_at

        # SQLite may return a naive datetime.
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)

        deadline = created_at + RESPONSE_TARGETS[request.priority]

        if current_time >= deadline:
            notifications.append({
                "wo_id": work_order.wo_id,
                "request_id": request.request_id,
                "priority": request.priority,
                "notification": "Notify maintenance supervisor"
            })

    return notifications
