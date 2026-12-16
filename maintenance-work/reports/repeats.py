from collections import defaultdict
from datetime import datetime, timedelta, timezone
from flask import current_app
from api.db import db
from api.models import RepairRecord, WorkOrder


def get_repeats(days=None, now=None):
    window = days if days is not None else current_app.config.get("REPEAT_WINDOW_DAYS", 30)
    ref_time = now or datetime.now(timezone.utc).replace(tzinfo=None)
    cutoff = ref_time - timedelta(days=window)

    rows = (
        db.session.query(WorkOrder.asset_id, RepairRecord.cause_code, WorkOrder.wo_id)
        .join(RepairRecord, WorkOrder.wo_id == RepairRecord.wo_id)
        .filter(WorkOrder.status == "closed", WorkOrder.closed_at >= cutoff)
        .all()
    )

    grouped = defaultdict(list)
    for asset_id, cause_code, wo_id in rows:
        grouped[(asset_id, cause_code)].append(wo_id)

    return [
        {"asset_id": asset_id, "cause_code": cause_code, "wo_ids": wo_ids}
        for (asset_id, cause_code), wo_ids in grouped.items()
        if len(wo_ids) >= 2
    ]
