# reports/mttr.py: Computes Mean Time To Repair (MTTR) by priority and overall.
# Supports saving and loading MTTR reports as JSON files.
import json
from pathlib import Path


def calculate_mttr(
    work_orders,
    repair_records,
    assets=None,
    asset_class=None,
    start_date=None,
    end_date=None,
):
    """Compute MTTR = sum(downtime_min) / count for closed work orders (F-07)."""
    record_by_wo = {r.wo_id: r for r in repair_records}
    if assets:
        asset_by_id = {a.asset_id: a for a in assets}
    else:
        asset_by_id = {}

    downtimes = []
    for wo in work_orders:
        if wo.status != 'closed':
            continue
        if asset_class:
            asset = asset_by_id.get(wo.asset_id)
            if asset is None or asset.asset_class != asset_class:
                continue
        if start_date and (wo.closed_at is None or wo.closed_at < start_date):
            continue
        if end_date and (wo.closed_at is None or wo.closed_at > end_date):
            continue

        record = record_by_wo.get(wo.wo_id)
        if record is not None:
            downtimes.append(record.downtime_min)

    if not downtimes:
        return {'mttr_min': 0.0, 'count': 0}

    avg = round(sum(downtimes) / len(downtimes), 2)
    return {'mttr_min': avg, 'count': len(downtimes)}


def save_report_json(report, path):
    """Write a report dictionary to JSON using a context manager."""
    target = Path(path)
    with target.open('w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    return target


def load_report_json(path):
    """Read a saved JSON report dictionary using a context manager."""
    source = Path(path)
    with source.open(encoding='utf-8') as f:
        data = json.load(f)
    return data

# End of reports/mttr.py: Exports calculate_mttr() -> dict, save_report_json() -> Path, load_report_json() -> dict.
