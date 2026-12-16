from datetime import datetime, timedelta
from api.db import db
from api.models import Asset, RepairRecord, WorkOrder


def _parse_dt(value, end_of_day=False):
    if not value:
        return None
    dt = datetime.fromisoformat(value)
    if end_of_day and len(value) == 10:
        dt = dt + timedelta(days=1) - timedelta(microseconds=1)
    return dt


def get_mttr(asset_class=None, date_from=None, date_to=None):
    query = (
        db.session.query(RepairRecord.downtime_min, Asset)
        .join(WorkOrder, RepairRecord.wo_id == WorkOrder.wo_id)
        .join(Asset, WorkOrder.asset_id == Asset.asset_id)
        .filter(WorkOrder.status == "closed")
    )

    dt_from = _parse_dt(date_from)
    dt_to = _parse_dt(date_to, end_of_day=True)
    if dt_from:
        query = query.filter(WorkOrder.closed_at >= dt_from)
    if dt_to:
        query = query.filter(WorkOrder.closed_at <= dt_to)

    rows = query.all()
    if asset_class:
        rows = [
            (dt_min, asset)
            for dt_min, asset in rows
            if asset.criticality == asset_class
            or asset.zone == asset_class
            or asset_class in (asset.energy_types or [])
        ]

    count = len(rows)
    mttr_min = round(sum(dt_min for dt_min, _ in rows) / count, 2) if count else 0
    return {"mttr_min": mttr_min, "count": count}
