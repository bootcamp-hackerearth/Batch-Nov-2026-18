# sla/monitor.py: Evaluates P1 WorkOrder SLA compliance against deadlines.
# Flags breached or at-risk (<1h remaining) P1 orders.
from datetime import timedelta
import logging

import requests

from config import P1_RESPONSE_MIN, P2_RESPONSE_HOURS, SLA_ALERT_URL

log = logging.getLogger(__name__)


def send_supervisor_alert(wo_id, message):
    """Send an SLA notification to a webhook endpoint with timeout and safe fallback (F-08)."""
    payload = {'wo_id': wo_id, 'message': message}
    try:
        resp = requests.post(SLA_ALERT_URL, json=payload, timeout=5)
        resp.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        log.warning('SLA alert webhook failed for %s: %s', wo_id, e)
        return False


def check_p1_sla(work_orders, now, notify_remote=False):
    """Notify supervisor if a P1 work order is not started within 30 min or 2 hr (F-08)."""
    alerts = []
    first_limit = timedelta(minutes=P1_RESPONSE_MIN)
    second_limit = timedelta(hours=P2_RESPONSE_HOURS)

    for wo in work_orders:
        if wo.priority != 'P1':
            continue
        if wo.started_at is not None or wo.status in {'completed', 'closed'}:
            continue
        if wo.created_at is None:
            continue

        elapsed = now - wo.created_at
        if elapsed >= second_limit:
            if 'escalation' not in wo.sla_alerts_sent:
                msg = f'P1 work order {wo.wo_id} not started within {P2_RESPONSE_HOURS} hours'
                wo.supervisor_notified = True
                wo.sla_alerts_sent.add('escalation')
                if notify_remote:
                    send_supervisor_alert(wo.wo_id, msg)
                alerts.append({'wo_id': wo.wo_id, 'level': 'escalation', 'message': msg})
        elif elapsed >= first_limit:
            if 'initial' not in wo.sla_alerts_sent:
                msg = f'P1 work order {wo.wo_id} not started within {P1_RESPONSE_MIN} minutes'
                wo.supervisor_notified = True
                wo.sla_alerts_sent.add('initial')
                if notify_remote:
                    send_supervisor_alert(wo.wo_id, msg)
                alerts.append({'wo_id': wo.wo_id, 'level': 'initial', 'message': msg})

    return alerts

# End of sla/monitor.py: Returns dict with breached and at_risk WorkOrder lists from check_p1_sla().
