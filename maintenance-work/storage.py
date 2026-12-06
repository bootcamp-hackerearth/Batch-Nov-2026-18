import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from models import (
    Asset,
    BreakdownRequest,
    PartIssue,
    RepairRecord,
    Technician,
    WorkOrder,
)


DATA_FILE = Path(__file__).resolve().parent / "maintenance_data.json"


def _load_document():
    if not DATA_FILE.exists():
        return {}

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def _parse_datetime(value):
    if value is None:
        return None
    return datetime.fromisoformat(value)


def _format_datetime(value):
    if value is None:
        return None
    return value.isoformat()


def load_data():
    data = _load_document()

    assets = [Asset(**item) for item in data.get("assets", [])]

    requests = []
    for item in data.get("requests", []):
        values = item.copy()
        values["created_at"] = _parse_datetime(values.get("created_at"))
        requests.append(BreakdownRequest(**values))

    work_orders = []
    for item in data.get("work_orders", []):
        values = item.copy()
        values["due_by"] = _parse_datetime(values.get("due_by"))
        for field in ("started_at", "completed_at", "closed_at"):
            values[field] = _parse_datetime(values.get(field))
        work_orders.append(WorkOrder(**values))

    technicians = [
        Technician(**item) for item in data.get("technicians", [])
    ]

    part_issues = [
        PartIssue(**item) for item in data.get("part_issues", [])
    ]

    repair_records = [
        RepairRecord(**item) for item in data.get("repair_records", [])
    ]

    return (
        assets,
        requests,
        work_orders,
        technicians,
        part_issues,
        repair_records,
    )


def load_spare_stock():
    return dict(_load_document().get("spare_stock", {}))


def save_data(
    assets,
    requests,
    work_orders,
    technicians,
    part_issues,
    repair_records,
    *,
    spare_stock=None,
):
    data = {
        "assets": [asdict(item) for item in assets],
        "requests": [asdict(item) for item in requests],
        "work_orders": [asdict(item) for item in work_orders],
        "technicians": [asdict(item) for item in technicians],
        "part_issues": [asdict(item) for item in part_issues],
        "repair_records": [asdict(item) for item in repair_records],
        "spare_stock": dict(spare_stock or {}),
    }

    for item in data["requests"]:
        item["created_at"] = _format_datetime(item["created_at"])

    for item in data["work_orders"]:
        item["due_by"] = _format_datetime(item["due_by"])
        for field in ("started_at", "completed_at", "closed_at"):
            item[field] = _format_datetime(item[field])

    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
