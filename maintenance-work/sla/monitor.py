from datetime import datetime, timezone
from typing import Optional


def is_sla_breached(
    status: str,
    due_by: Optional[datetime],
    now: Optional[datetime] = None,
) -> bool:
  if status == "closed" or due_by is None:
    return False
  ref = now or datetime.now(timezone.utc)
  due = due_by if due_by.tzinfo else due_by.replace(tzinfo=timezone.utc)
  return ref > due