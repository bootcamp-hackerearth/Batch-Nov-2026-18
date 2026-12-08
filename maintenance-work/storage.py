import json
import os
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any

from intake.request import Assets, Requests
from workorders.lifecycle import WorkOrder
from workorders.dispatch import Technician
from workorders.parts import PartIssue
from workorders.repair import RepairRecord


DATA_FILE = Path(
    os.getenv("MAINTENANCE_DATA_FILE", "maintenance_data.json")
)


def save_data(
    assets: list[Assets],
    requests: list[Requests],
    work_orders: list[WorkOrder],
    technicians: list[Technician],
    part_issues: list[PartIssue],
    repair_records: list[RepairRecord],
    *,
    spare_stock: dict[str, int] | None = None,
    spare_unit_costs: dict[str, float] | None = None,
    spare_price_history: dict[str, list[float]] | None = None
) -> None:
    data: dict[str, Any] = {
        "assets": [asdict(item) for item in assets],
        "requests": [asdict(item) for item in requests],
        "work_orders": [asdict(item) for item in work_orders],
        "technicians": [asdict(item) for item in technicians],
        "part_issues": [asdict(item) for item in part_issues],
        "repair_records": [asdict(item) for item in repair_records],
        "spare_stock": spare_stock if spare_stock is not None else {},
        "spare_unit_costs": (
            spare_unit_costs if spare_unit_costs is not None else {}
        ),
        "spare_price_history": (
            spare_price_history if spare_price_history is not None else {}
        )
    }

    for item in data["requests"]:
        item["created_at"] = item["created_at"].isoformat()

    for item in data["work_orders"]:
        item["due_by"] = item["due_by"].isoformat()

        for field in ["started_at", "completed_at", "closed_at"]:
            if item[field] is not None:
                item[field] = item[field].isoformat()

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def load_spare_stock() -> dict[str, int]:
    if not DATA_FILE.exists():
        return {}

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("spare_stock", {})


def load_spare_unit_costs() -> dict[str, float]:
    if not DATA_FILE.exists():
        return {}

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("spare_unit_costs", {})


def load_spare_price_history() -> dict[str, list[float]]:
    if not DATA_FILE.exists():
        return {}

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("spare_price_history", {})


def load_data() -> tuple[
    list[Assets],
    list[Requests],
    list[WorkOrder],
    list[Technician],
    list[PartIssue],
    list[RepairRecord]
]:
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
        item["created_at"] = datetime.fromisoformat(item["created_at"])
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
