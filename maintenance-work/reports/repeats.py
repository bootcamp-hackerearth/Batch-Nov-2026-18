from datetime import datetime, timedelta, timezone
from flask import current_app
from sqlalchemy import func
from api.db import db
from api.models import Asset, BreakdownRequest, RepairRecord, WorkOrder


def get_repeats(days=None, now=None):
    window = days if days is not None else current_app.config.get("REPEAT_WINDOW_DAYS", 30)
    ref_time = now or datetime.now(timezone.utc).replace(tzinfo=None)
    cutoff = ref_time - timedelta(days=window)

    rows = (
        db.session.query(
            Asset.asset_id,
            RepairRecord.cause_code,
            func.group_concat(WorkOrder.wo_id),
        )
        .join(WorkOrder, Asset.asset_id == WorkOrder.asset_id)
        .join(BreakdownRequest, WorkOrder.request_id == BreakdownRequest.request_id)
        .join(RepairRecord, WorkOrder.wo_id == RepairRecord.wo_id)
        .filter(WorkOrder.status == "closed", WorkOrder.closed_at >= cutoff)
        .group_by(Asset.asset_id, RepairRecord.cause_code)
        .having(func.count(WorkOrder.wo_id) >= 2)
        .all()
    )

    return [
        {"asset_id": asset_id, "cause_code": cause_code, "wo_ids": wo_ids.split(",")}
        for asset_id, cause_code, wo_ids in rows
    ]
