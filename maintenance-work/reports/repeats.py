from collections import defaultdict
from datetime import timedelta

from config import REPEAT_WINDOW_DAYS


def _group_closed_failure_events(work_orders, record_by_wo):
    """Collect (event_time, wo_id) entries keyed by (asset_id, cause_code)."""
    grouped = defaultdict(list)
    for wo in work_orders:
        if wo.status != "closed":
            continue
        record = record_by_wo.get(wo.wo_id)
        event_time = wo.closed_at or wo.created_at
        if record is None or event_time is None:
            continue
        grouped[(wo.asset_id, record.cause_code)].append((event_time, wo.wo_id))
    return grouped


def find_repeat_failures(work_orders, repair_records, window_days=REPEAT_WINDOW_DAYS):
    """Find same (asset_id, cause_code) failures occurring within window_days (F-07, R-07)."""
    record_by_wo = {r.wo_id: r for r in repair_records}
    grouped = _group_closed_failure_events(work_orders, record_by_wo)

    repeats = []
    max_gap = timedelta(days=window_days)

    for (asset_id, cause_code), events in sorted(grouped.items()):
        ordered_events = sorted(events, key=lambda item: item[0])
        flagged_map = {}

        for prev_event, curr_event in zip(ordered_events, ordered_events[1:]):
            prev_time, prev_id = prev_event
            curr_time, curr_id = curr_event
            if curr_time - prev_time <= max_gap:
                flagged_map[prev_id] = None
                flagged_map[curr_id] = None

        flagged_wo_ids = list(flagged_map.keys())
        if flagged_wo_ids:
            repeats.append(
                {
                    "asset_id": asset_id,
                    "cause_code": cause_code,
                    "wo_ids": flagged_wo_ids,
                }
            )

    return repeats


def has_repeat_failure(
    work_orders_or_cause,
    repair_records_or_time,
    prior_records=None,
    window_days=REPEAT_WINDOW_DAYS,
):
    """Return True if a repeat failure exists within window_days."""
    if isinstance(work_orders_or_cause, str):
        cause_code = work_orders_or_cause
        event_time = repair_records_or_time
        history = prior_records or []
        max_gap = timedelta(days=window_days)
        for item in history:
            if isinstance(item, tuple) and len(item) == 2:
                rec, past_time = item
                rec_cause = getattr(rec, "cause_code", rec)
            else:
                rec_cause = getattr(item, "cause_code", None)
                past_time = getattr(item, "closed_at", None) or getattr(
                    item, "created_at", None
                )
            if rec_cause == cause_code and past_time is not None:
                if abs(event_time - past_time) <= max_gap:
                    return True
        return False

    return (
        len(
            find_repeat_failures(
                work_orders_or_cause,
                repair_records_or_time,
                window_days=window_days,
            )
        )
        > 0
    )