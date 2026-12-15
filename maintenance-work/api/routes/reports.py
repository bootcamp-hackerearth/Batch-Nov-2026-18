"""S2-T21: Reporting route for Mean Time To Repair (MTTR)."""

from datetime import datetime, time, timezone

from flask import Blueprint, current_app, jsonify, request
from flask.typing import ResponseReturnValue
from sqlalchemy import select

from db_models import AssetModel, RepairRecordModel, WorkOrderModel
from reports.mttr import calculate_mttr

reports_bp = Blueprint('reports', __name__)


def _as_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


def _parse_bound(raw: str | None, *, end_of_day: bool = False) -> datetime | None:
    if not raw:
        return None
    text = raw.strip()
    if len(text) == 10 and 'T' not in text and ' ' not in text:
        parsed_date = datetime.strptime(text, '%Y-%m-%d').date()
        boundary = time.max if end_of_day else time.min
        return datetime.combine(parsed_date, boundary, tzinfo=timezone.utc)
    normalized = text[:-1] + '+00:00' if text.endswith('Z') else text
    return _as_utc(datetime.fromisoformat(normalized))


@reports_bp.route('/mttr', methods=['GET'])
def get_mttr_report() -> ResponseReturnValue:
    asset_class = request.args.get('asset_class') or None
    try:
        start_date = _parse_bound(request.args.get('from'), end_of_day=False)
        end_date = _parse_bound(request.args.get('to'), end_of_day=True)
    except ValueError:
        return jsonify({'error': 'from/to must be ISO date or datetime strings'}), 400

    session_factory = current_app.extensions['session_factory']
    with session_factory() as db:
        assets = list(db.scalars(select(AssetModel)).all())
        work_orders = list(
            db.scalars(select(WorkOrderModel).where(WorkOrderModel.status == 'closed')).all()
        )
        records = list(db.scalars(select(RepairRecordModel)).all())

    for wo in work_orders:
        wo.closed_at = _as_utc(wo.closed_at)

    report = calculate_mttr(
        work_orders,
        records,
        assets=assets,
        asset_class=asset_class,
        start_date=start_date,
        end_date=end_date,
    )
    return jsonify(report), 200
