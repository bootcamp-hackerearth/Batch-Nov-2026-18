from datetime import datetime, timedelta, timezone

from config import P1_RESPONSE_MIN, P2_RESPONSE_HOURS
from decorators import logged, timed


@logged
@timed
def monitor_sla(work_orders, requests, now=None):
    now = now or datetime.now(timezone.utc)
    requests_by_id = {
        request.request_id: request for request in requests
    }

    notifications = []
    for work_order in work_orders:
        if work_order.started_at is not None:
            continue
        if work_order.status not in {"new", "assigned"}:
            continue

        request = requests_by_id.get(work_order.request_id)
        if request is None:
            continue

        if request.priority == "P1":
            p1_due = request.created_at + timedelta(minutes=P1_RESPONSE_MIN)
            p2_due = request.created_at + timedelta(hours=P2_RESPONSE_HOURS)

            if now >= p2_due:
                notifications.append(
                    {
                        "wo_id": work_order.wo_id,
                        "priority": "P1",
                        "level": 2,
                        "message": f"P1 work order still not started at the P2 target",
                    }
                )
            elif now >= p1_due:
                notifications.append(
                    {
                        "wo_id": work_order.wo_id,
                        "priority": "P1",
                        "level": 1,
                        "message": f"P1 work order not started within {P1_RESPONSE_MIN} minutes",
                    }
                )
        elif request.priority == "P2":
            p2_due = request.created_at + timedelta(hours=P2_RESPONSE_HOURS)

            if now >= p2_due:
                notifications.append(
                    {
                        "wo_id": work_order.wo_id,
                        "priority": "P2",
                        "level": 1,
                        "message": f"P2 work order not started within {P2_RESPONSE_HOURS} hours",
                    }
                )

    return notifications
