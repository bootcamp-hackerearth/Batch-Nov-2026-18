
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from models import (
    BreakdownRequest,
    RepairRecord,
    WorkOrder
)


def get_repeat_failures(db, days=30):
    if days < 1:
        raise ValueError("Days must be at least 1")

    cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)

    query = (
        select(
            WorkOrder.asset_id,
            RepairRecord.cause_code,
            WorkOrder.wo_id
        )
        .join(
            RepairRecord,
            WorkOrder.wo_id == RepairRecord.wo_id
        )
        .join(
            BreakdownRequest,
            WorkOrder.request_id == BreakdownRequest.request_id
        )
        .where(BreakdownRequest.created_at >= cutoff_date)
        .order_by(BreakdownRequest.created_at)
    )

    records = db.execute(query).all()

    grouped = {}

    for asset_id, cause_code, wo_id in records:
        key = (asset_id, cause_code)

        if key not in grouped:
            grouped[key] = []

        grouped[key].append(wo_id)

    result = []

    for (asset_id, cause_code), wo_ids in grouped.items():
        if len(wo_ids) >= 2:
            result.append({
                "asset_id": asset_id,
                "cause_code": cause_code,
                "wo_ids": wo_ids
            })

    return result
