from datetime import datetime, timedelta
from sqlalchemy import String, cast, func, or_
from api.db import db
from api.models import Asset, BreakdownRequest, RepairRecord, WorkOrder


def _parse_dt(value, end_of_day=False):
    if not value:
        return None
    dt = datetime.fromisoformat(value)
    if end_of_day and len(value) == 10:
        dt = dt + timedelta(days=1) - timedelta(microseconds=1)
    return dt


def get_mttr(asset_class=None, date_from=None, date_to=None):
    query = (
        db.session.query(
            func.sum(RepairRecord.downtime_min),
            func.count(WorkOrder.wo_id),
        )
        .join(WorkOrder, RepairRecord.wo_id == WorkOrder.wo_id)
        .join(BreakdownRequest, WorkOrder.request_id == BreakdownRequest.request_id)
        .join(Asset, WorkOrder.asset_id == Asset.asset_id)
        .filter(WorkOrder.status == "closed")
    )

    dt_from = _parse_dt(date_from)
    dt_to = _parse_dt(date_to, end_of_day=True)
    if dt_from:
        query = query.filter(WorkOrder.closed_at >= dt_from)
    if dt_to:
        query = query.filter(WorkOrder.closed_at <= dt_to)
    if asset_class:
        query = query.filter(
            or_(
                Asset.criticality == asset_class,
                Asset.zone == asset_class,
                cast(Asset.energy_types, String).like(f'%"{asset_class}"%'),
            )
        )

    total_min, count = query.one()
    mttr_min = round(float(total_min) / count, 2) if count else 0
    return {"mttr_min": mttr_min, "count": count}
