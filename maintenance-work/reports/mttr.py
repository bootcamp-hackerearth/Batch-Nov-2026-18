
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import func

from models import WorkOrder, Asset, RepairRecord


def get_mttr(db, asset_class=None, from_date=None, to_date=None):
    query = (
        db.query(
            func.avg(RepairRecord.downtime_min),
            func.count(WorkOrder.wo_id)
        )
        .join(Asset, WorkOrder.asset_id == Asset.asset_id)
        .join(RepairRecord, WorkOrder.wo_id == RepairRecord.wo_id)
        .filter(WorkOrder.status == "closed")
    )

    # asset_class is mapped to Asset.criticality (A, B, or C)
    if asset_class:
        query = query.filter(Asset.criticality == asset_class)

    if from_date:
        start_date = date.fromisoformat(from_date)
        start_datetime = datetime.combine(
            start_date, time.min, tzinfo=timezone.utc
        )
        query = query.filter(WorkOrder.closed_at >= start_datetime)

    if to_date:
        end_date = date.fromisoformat(to_date) + timedelta(days=1)
        end_datetime = datetime.combine(
            end_date, time.min, tzinfo=timezone.utc
        )
        query = query.filter(WorkOrder.closed_at < end_datetime)

    average_downtime, count = query.one()

    return {
        "mttr_min": round(float(average_downtime), 2)
        if average_downtime is not None else 0,
        "count": count
    }
