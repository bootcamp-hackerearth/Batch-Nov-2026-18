from collections import defaultdict
from datetime import datetime, timedelta
from typing import Any

from config import REPEAT_WINDOW_DAYS
from models import RepairRecord, WorkOrder


def find_repeat_failures(
    work_orders: list[WorkOrder],
    repair_records: list[RepairRecord],
    window_days: int = REPEAT_WINDOW_DAYS,
) -> list[dict[str, Any]]:
    """Find same (asset_id, cause_code) failures occurring within window_days (F-07, R-07)."""
    record_by_wo = {r.wo_id: r for r in repair_records}
    grouped: dict[tuple[str, str], list[tuple[datetime, str]]] = defaultdict(list)

    for wo in work_orders:
        if wo.status != 'closed':
            continue
        record = record_by_wo.get(wo.wo_id)
        event_time = wo.closed_at or wo.created_at
        if record is None or event_time is None:
            continue
        grouped[(wo.asset_id, record.cause_code)].append((event_time, wo.wo_id))

    repeats: list[dict[str, Any]] = []
    max_gap = timedelta(days=window_days)

    for (asset_id, cause_code), events in sorted(grouped.items()):
        events.sort(key=lambda item: item[0])
        flagged_wo_ids: list[str] = []
        for idx in range(1, len(events)):
            prev_time, prev_id = events[idx - 1]
            curr_time, curr_id = events[idx]
            if curr_time - prev_time <= max_gap:
                if prev_id not in flagged_wo_ids:
                    flagged_wo_ids.append(prev_id)
                if curr_id not in flagged_wo_ids:
                    flagged_wo_ids.append(curr_id)

        if flagged_wo_ids:
            repeats.append(
                {
                    'asset_id': asset_id,
                    'cause_code': cause_code,
                    'wo_ids': flagged_wo_ids,
                }
            )

    return repeats
