from datetime import datetime
import json
from pathlib import Path
from typing import Any

from models import Asset, RepairRecord, WorkOrder


def calculate_mttr(
    work_orders: list[WorkOrder],
    repair_records: list[RepairRecord],
    assets: list[Asset] | None = None,
    asset_class: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
) -> dict[str, float | int]:
    """Compute MTTR = sum(downtime_min) / count for closed work orders (F-07)."""
    record_by_wo = {r.wo_id: r for r in repair_records}
    asset_by_id = {a.asset_id: a for a in assets} if assets else {}

    downtimes: list[int] = []
    for wo in work_orders:
        if wo.status != 'closed':
            continue
        if asset_class and wo.asset_id in asset_by_id:
            if asset_by_id[wo.asset_id].asset_class != asset_class:
                continue
        if start_date and wo.closed_at and wo.closed_at < start_date:
            continue
        if end_date and wo.closed_at and wo.closed_at > end_date:
            continue

        record = record_by_wo.get(wo.wo_id)
        if record is not None:
            downtimes.append(record.downtime_min)

    if not downtimes:
        return {'mttr_min': 0.0, 'count': 0}

    avg = round(sum(downtimes) / len(downtimes), 2)
    return {'mttr_min': avg, 'count': len(downtimes)}


def save_report_json(report: dict[str, Any], path: str | Path) -> Path:
    """Write a report dictionary to JSON using a context manager."""
    target = Path(path)
    with target.open('w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    return target


def load_report_json(path: str | Path) -> dict[str, Any]:
    """Read a saved JSON report dictionary using a context manager."""
    source = Path(path)
    with source.open(encoding='utf-8') as f:
        data: dict[str, Any] = json.load(f)
    return data
