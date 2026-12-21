from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Set, Tuple


def find_repeat_failures(
    records: List[Tuple[str, str, str, datetime]],
    window_days: int = 30,
    now: Optional[datetime] = None,
) -> List[Dict[str, object]]:
  reference = now or datetime.now(timezone.utc)
  cutoff = reference - timedelta(days=window_days)
  grouped: Dict[Tuple[str, str], List[Tuple[datetime, str]]] = {}
  for asset_id, cause_code, wo_id, created_at in records:
    ts = (
        created_at
        if created_at.tzinfo
        else created_at.replace(tzinfo=timezone.utc)
    )
    if ts >= cutoff:
      grouped.setdefault((asset_id, cause_code), []).append((ts, wo_id))
  results: List[Dict[str, object]] = []
  for (asset_id, cause_code), items in grouped.items():
    if len(items) >= 2:
      items.sort(key=lambda x: x[0])
      results.append({
          "asset_id": asset_id,
          "cause_code": cause_code,
          "wo_ids": [wo_id for _, wo_id in items],
      })
  return results