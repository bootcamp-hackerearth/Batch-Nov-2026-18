import logging
from datetime import datetime, timedelta, timezone
from flask import current_app
from api.db import db
from api.models import BreakdownRequest, WorkOrder

logger = logging.getLogger(__name__)


def send_supervisor_alert(wo_id, level):
    alert = {"wo_id": wo_id, "recipient": "maintenance_supervisor", "level": level}
    logger.warning("SLA alert sent to maintenance_supervisor: wo_id=%s level=%s", wo_id, level)
    return alert


def check_sla_breaches(now=None, notify=send_supervisor_alert):
    ref_time = now or datetime.now(timezone.utc).replace(tzinfo=None)
    p1_limit = timedelta(minutes=current_app.config.get("P1_RESPONSE_MIN", 30))
    p2_limit = timedelta(hours=current_app.config.get("P2_RESPONSE_HOURS", 2))

    rows = (
        db.session.query(WorkOrder, BreakdownRequest)
        .join(BreakdownRequest, WorkOrder.request_id == BreakdownRequest.request_id)
        .filter(
            BreakdownRequest.priority == "P1",
            WorkOrder.started_at.is_(None),
            WorkOrder.status.notin_({"completed", "closed"}),
        )
        .all()
    )

    notifications = []
    for wo, req in rows:
        elapsed = ref_time - req.created_at
        if elapsed >= p1_limit:
            notifications.append(notify(wo.wo_id, "P1_breach"))
        if elapsed >= p2_limit:
            notifications.append(notify(wo.wo_id, "P2_escalation"))
    return notifications
