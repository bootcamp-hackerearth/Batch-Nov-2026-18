"""Reporting routes for MTTR and 30-day repeat failures (S2-T21, S2-T24)."""

from datetime import datetime, time, timezone

from flask import Blueprint, current_app, jsonify, request
from sqlalchemy import select

from config import REPEAT_WINDOW_DAYS
from db_models import AssetModel, RepairRecordModel, WorkOrderModel
from reports.mttr import calculate_mttr
from reports.repeats import find_repeat_failures

reports_bp = Blueprint('reports', __name__)


def _as_utc(dt):
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _parse_bound(raw, end_of_day=False):
    if not raw:
        return None
    text = raw.strip()
    if len(text) == 10 and 'T' not in text and ' ' not in text:
        parsed_date = datetime.strptime(text, '%Y-%m-%d').date()
        if end_of_day:
            boundary_time = time.max
        else:
            boundary_time = time.min
        return datetime.combine(parsed_date, boundary_time, tzinfo=timezone.utc)

    if text.endswith('Z'):
        text = text[:-1] + '+00:00'
    return _as_utc(datetime.fromisoformat(text))


def _load_closed_data():
    with current_app.extensions['session_factory']() as db:
        assets = list(db.scalars(select(AssetModel)).all())
        work_orders = list(db.scalars(select(WorkOrderModel).where(WorkOrderModel.status == 'closed')).all())
        records = list(db.scalars(select(RepairRecordModel)).all())
    for wo in work_orders:
        wo.closed_at = _as_utc(wo.closed_at)
    return assets, work_orders, records


@reports_bp.route('/mttr', methods=['GET'])
def get_mttr_report():
    try:
        start_date = _parse_bound(request.args.get('from'), end_of_day=False)
        end_date = _parse_bound(request.args.get('to'), end_of_day=True)
    except ValueError:
        return jsonify({'error': 'from/to must be ISO date or datetime strings'}), 400

    assets, work_orders, records = _load_closed_data()
    asset_class = request.args.get('asset_class') or None
    report = calculate_mttr(
        work_orders,
        records,
        assets=assets,
        asset_class=asset_class,
        start_date=start_date,
        end_date=end_date,
    )
    return jsonify(report), 200


@reports_bp.route('/repeats', methods=['GET'])
def get_repeat_failures():
    days_raw = request.args.get('days')
    try:
        if days_raw is None:
            days = REPEAT_WINDOW_DAYS
        else:
            days = int(days_raw)
    except ValueError:
        return jsonify({'error': 'days must be a positive integer'}), 400

    if days < 1:
        return jsonify({'error': 'days must be at least 1'}), 400

    _, work_orders, records = _load_closed_data()
    return jsonify(find_repeat_failures(work_orders, records, window_days=days)), 200
