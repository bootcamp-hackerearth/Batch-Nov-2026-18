from datetime import datetime, timezone
from sqlalchemy import exists, func, select
from sqlalchemy.orm import aliased
from api.db import db
from api.models import Asset, BreakdownRequest, WorkOrder


def get_latest_work_order_per_asset():
    br_sub = aliased(BreakdownRequest)
    latest_created = (
        select(func.max(br_sub.created_at))
        .where(br_sub.asset_id == Asset.asset_id)
        .correlate(Asset)
        .scalar_subquery()
    )

    rows = (
        db.session.query(Asset.asset_id, WorkOrder.wo_id, WorkOrder.status, BreakdownRequest.created_at)
        .join(BreakdownRequest, BreakdownRequest.asset_id == Asset.asset_id)
        .join(WorkOrder, WorkOrder.request_id == BreakdownRequest.request_id)
        .filter(BreakdownRequest.created_at == latest_created)
        .all()
    )

    return [
        {
            "asset_id": asset_id,
            "wo_id": wo_id,
            "status": status,
            "created_at": created_at.isoformat(),
        }
        for asset_id, wo_id, status, created_at in rows
    ]


def get_overdue_assets(now=None):
    ref_time = now or datetime.now(timezone.utc).replace(tzinfo=None)
    overdue_wo = (
        select(WorkOrder.wo_id)
        .where(
            WorkOrder.asset_id == Asset.asset_id,
            WorkOrder.status.notin_({"completed", "closed"}),
            WorkOrder.due_by < ref_time,
        )
        .correlate(Asset)
    )

    assets = db.session.query(Asset).filter(exists(overdue_wo)).all()
    return [{"asset_id": a.asset_id, "zone": a.zone, "criticality": a.criticality} for a in assets]
