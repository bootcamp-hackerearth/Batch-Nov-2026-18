from datetime import datetime, timedelta, timezone
from sla.monitor import is_sla_breached


def test_sla_breached_when_past_due_and_open():
  now = datetime.now(timezone.utc)
  assert is_sla_breached("assigned", now - timedelta(minutes=5), now=now) is True
  assert is_sla_breached("closed", now - timedelta(minutes=5), now=now) is False