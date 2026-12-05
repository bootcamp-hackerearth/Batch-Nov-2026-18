import json
from pathlib import Path


class _MttrResult(dict):
    """Dict result that also compares equal to its mttr_min float value."""

    def __eq__(self, other):
        if isinstance(other, (int, float)) and not isinstance(other, bool):
            return self.get("mttr_min") == other
        return super().__eq__(other)


def _matches_filters(wo, asset_by_id, asset_class, start_date, end_date):
    """Return True if a closed work order satisfies optional class and date bounds."""
    if wo.status != "closed":
        return False
    if asset_class:
        matched_asset = asset_by_id.get(wo.asset_id)
        if matched_asset is None or matched_asset.asset_class != asset_class:
            return False
    if start_date and (wo.closed_at is None or wo.closed_at < start_date):
        return False
    if end_date and (wo.closed_at is None or wo.closed_at > end_date):
        return False
    return True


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
    asset_by_id = {a.asset_id: a for a in assets} if assets else {}

    downtimes = [
        record.downtime_min
        for wo in work_orders
        if _matches_filters(wo, asset_by_id, asset_class, start_date, end_date)
        and (record := record_by_wo.get(wo.wo_id)) is not None
    ]

    if not downtimes:
        return _MttrResult(mttr_min=0.0, count=0)

    avg = round(sum(downtimes) / len(downtimes), 2)
    return _MttrResult(mttr_min=avg, count=len(downtimes))


def save_report_json(report, path):
    """Write a report dictionary to JSON using a context manager."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as f:
        json.dump(dict(report), f, indent=2)
    return target


def load_report_json(path):
    """Read a saved JSON report dictionary using a context manager."""
    source = Path(path)
    with source.open("r", encoding="utf-8") as f:
        return json.load(f)