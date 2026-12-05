from datetime import timedelta
import logging

import requests

from config import (
    P1_RESPONSE_MIN,
    P2_RESPONSE_HOURS,
    P3_RESPONSE_HOURS,
    P4_RESPONSE_WORKDAYS,
    SLA_ALERT_URL,
)

log = logging.getLogger(__name__)


def calculate_due_by(created_at, priority):
    """Compute SLA due timestamp from creation time and priority tier (R-02)."""
    deltas = {
        "P1": timedelta(minutes=P1_RESPONSE_MIN),
        "P2": timedelta(hours=P2_RESPONSE_HOURS),
        "P3": timedelta(hours=P3_RESPONSE_HOURS),
        "P4": timedelta(days=P4_RESPONSE_WORKDAYS),
    }
    return created_at + deltas.get(priority, timedelta(hours=P3_RESPONSE_HOURS))


def send_supervisor_alert(wo_id, message):
    """Send an SLA notification to a webhook endpoint with timeout and safe fallback (F-08)."""
    payload = {"wo_id": wo_id, "message": message}
    try:
        resp = requests.post(SLA_ALERT_URL, json=payload, timeout=5)
        resp.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        log.warning("SLA alert webhook failed for %s: %s", wo_id, e)
        return False


def _record_alert(wo, level, message, notify_remote, alerts):
    """Mark SLA alert level on work order, optionally post webhook, and append entry."""
    wo.supervisor_notified = True
    wo.sla_alerts_sent.add(level)
    if notify_remote:
        send_supervisor_alert(wo.wo_id, message)
    alerts.append({"wo_id": wo.wo_id, "level": level, "message": message})


def check_p1_sla(work_orders, now, notify_remote=False):
    """Notify supervisor if a P1 work order is not started within 30 min or 2 hr (F-08)."""
    alerts = []
    first_limit = timedelta(minutes=P1_RESPONSE_MIN)
    second_limit = timedelta(hours=P2_RESPONSE_HOURS)

    for wo in work_orders:
        if wo.started_at is not None or wo.status in {"completed", "closed"}:
            continue

        created = wo.created_at
        if created is None and wo.due_by is not None:
            created = wo.due_by - first_limit
            is_monitored = wo.priority == "P1" or (
                wo.priority == "P3" and wo.status in {"new", "assigned", "in_progress", "waiting_parts"}
            )
        else:
            is_monitored = wo.priority == "P1"

        if not is_monitored or created is None:
            continue

        elapsed = now - created
        if elapsed >= second_limit and "escalation" not in wo.sla_alerts_sent:
            msg = f"P1 work order {wo.wo_id} not started within {P2_RESPONSE_HOURS} hours"
            _record_alert(wo, "escalation", msg, notify_remote, alerts)
        elif elapsed >= first_limit and "initial" not in wo.sla_alerts_sent:
            msg = f"P1 work order {wo.wo_id} not started within {P1_RESPONSE_MIN} minutes"
            _record_alert(wo, "initial", msg, notify_remote, alerts)

    return alerts


monitor_unstarted_p1_sla = check_p1_sla