# reports/repeats.py: Detects repeat failures within window_days and asset-level correlated queries.
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from sqlalchemy import exists, func, select
from sqlalchemy.orm import aliased

from config import REPEAT_WINDOW_DAYS
from db_models import AssetModel, BreakdownRequestModel, WorkOrderModel


def _by_event_time(item):
    return item[0]


def find_repeat_failures(work_orders, repair_records, window_days=REPEAT_WINDOW_DAYS):
    """Find same (asset_id, cause_code) failures occurring within window_days (F-07, R-07)."""
    record_by_wo = {}
    for record in repair_records:
        record_by_wo[record.wo_id] = record

    grouped = defaultdict(list)
    for wo in work_orders:
        if wo.status != 'closed':
            continue
        record = record_by_wo.get(wo.wo_id)
        event_time = wo.closed_at or wo.created_at
        if record is None or event_time is None:
            continue
        grouped[(wo.asset_id, record.cause_code)].append((event_time, wo.wo_id))

    repeats = []
    max_gap = timedelta(days=window_days)

    for (asset_id, cause_code), events in sorted(grouped.items()):
        events.sort(key=_by_event_time)
        flagged_wo_ids = []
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


def query_latest_work_orders(db):
    """Return each asset's latest work order using a correlated MAX(created_at) subquery."""
    req_sub = aliased(BreakdownRequestModel)
    latest_ts = (
        select(func.max(req_sub.created_at))
        .where(req_sub.asset_id == AssetModel.asset_id)
        .correlate(AssetModel)
        .scalar_subquery()
    )
    stmt = (
        select(AssetModel.asset_id, WorkOrderModel.wo_id, WorkOrderModel.status, BreakdownRequestModel.created_at)
        .join(BreakdownRequestModel, BreakdownRequestModel.asset_id == AssetModel.asset_id)
        .join(WorkOrderModel, WorkOrderModel.request_id == BreakdownRequestModel.request_id)
        .where(BreakdownRequestModel.created_at == latest_ts)
    )
    results = []
    for asset_id, wo_id, status, created_at in db.execute(stmt).all():
        results.append(
            {
                'asset_id': asset_id,
                'wo_id': wo_id,
                'status': status,
                'created_at': created_at.isoformat(),
            }
        )
    return results


def query_overdue_assets(db, now=None):
    """Return assets with unclosed overdue work orders using a correlated EXISTS subquery."""
    ref_time = now or datetime.now(timezone.utc)
    overdue_wo = (
        select(WorkOrderModel.wo_id)
        .where(
            WorkOrderModel.asset_id == AssetModel.asset_id,
            WorkOrderModel.status.notin_(['completed', 'closed']),
            WorkOrderModel.due_by < ref_time,
        )
        .correlate(AssetModel)
    )
    assets = db.scalars(select(AssetModel).where(exists(overdue_wo))).all()
    results = []
    for asset in assets:
        results.append(
            {
                'asset_id': asset.asset_id,
                'zone': asset.zone,
                'criticality': asset.criticality,
            }
        )
    return results
