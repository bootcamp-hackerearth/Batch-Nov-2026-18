import json
import os
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from intake.request import Assets, Requests
from workorders.lifecycle import WorkOrder
from workorders.dispatch import Technician
from workorders.parts import PartIssue
from workorders.repair import RepairRecord


DATA_FILE = Path(
    os.getenv("MAINTENANCE_DATA_FILE", "maintenance_data.json")
)


def save_data(
    assets,
    requests,
    work_orders,
    technicians,
    part_issues,
    repair_records,
    *,
    spare_stock=None
):
    data = {
        "assets": [asdict(item) for item in assets],
        "requests": [asdict(item) for item in requests],
        "work_orders": [asdict(item) for item in work_orders],
        "technicians": [asdict(item) for item in technicians],
        "part_issues": [asdict(item) for item in part_issues],
        "repair_records": [asdict(item) for item in repair_records],
        "spare_stock": spare_stock if spare_stock is not None else {}
    }

    for item in data["requests"]:
        item["created_at"] = item["created_at"].isoformat()

    for item in data["work_orders"]:
        item["due_by"] = item["due_by"].isoformat()

        if item["started_at"] is not None:
            item["started_at"] = item["started_at"].isoformat()

        if item["completed_at"] is not None:
            item["completed_at"] = item["completed_at"].isoformat()

        if item["closed_at"] is not None:
            item["closed_at"] = item["closed_at"].isoformat()

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def load_spare_stock():
    if not DATA_FILE.exists():
        return {}

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("spare_stock", {})


def load_data():
    if not DATA_FILE.exists():
        return [], [], [], [], [], []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    assets = [
        Assets(**item)
        for item in data["assets"]
    ]

    requests = []

    for item in data["requests"]:
        item["created_at"] = datetime.fromisoformat(
            item["created_at"]
        )
        requests.append(Requests(**item))

    work_orders = []

    for item in data["work_orders"]:
        item["due_by"] = datetime.fromisoformat(item["due_by"])

        for field in ["started_at", "completed_at", "closed_at"]:
            if item[field] is not None:
                item[field] = datetime.fromisoformat(item[field])

        work_orders.append(WorkOrder(**item))

    technicians = [
        Technician(**item)
        for item in data["technicians"]
    ]

    part_issues = [
        PartIssue(**item)
        for item in data["part_issues"]
    ]

    repair_records = [
        RepairRecord(**item)
        for item in data["repair_records"]
    ]

    return (
        assets,
        requests,
        work_orders,
        technicians,
        part_issues,
        repair_records
    )