import random
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from typing import Any

from models import Asset, Technician
from storage import load_data, load_spare_stock, save_data

ZONES = [f"Zone {n}" for n in range(1, 6)]
CRITICALITIES = ["A", "B", "C"]
SKILLS = ["electrical", "mechanical", "hydraulic"]
CAUSE_CODES = [f"CAUSE-{n:02d}" for n in range(1, 11)]
SHIFTS = ["A", "B", "C"]

TARGET_ASSETS = 40
TARGET_TECHNICIANS = 12
TARGET_PARTS = 10


def generate_assets(rng, count=TARGET_ASSETS):
    for n in range(1, count + 1):
        yield Asset(
            asset_id=f"A-{n:03d}",
            zone=rng.choice(ZONES),
            criticality=rng.choice(CRITICALITIES),
            energy_types=rng.sample(SKILLS, rng.randint(0, 2)),
            cause_codes=rng.sample(CAUSE_CODES, 3),
        )


def generate_technicians(rng, count=TARGET_TECHNICIANS):
    for n in range(1, count + 1):
        yield Technician(
            tech_id=f"T-{n:03d}",
            skills=rng.sample(SKILLS, rng.randint(1, 2)),
            zone=rng.choice(ZONES),
            shift=rng.choice(SHIFTS),
            on_call=rng.random() < 0.25,
        )


def generate_parts(rng, count=TARGET_PARTS):
    for n in range(1, count + 1):
        yield f"PART-{n:03d}", rng.randint(3, 20)


def top_up_assets(assets, rng):
    existing_ids = {asset.asset_id for asset in assets}

    for asset in generate_assets(rng, TARGET_ASSETS):
        if len(assets) >= TARGET_ASSETS:
            break
        if asset.asset_id in existing_ids:
            continue
        assets.append(asset)
        existing_ids.add(asset.asset_id)


def top_up_technicians(technicians, rng):
    existing_ids = {technician.tech_id for technician in technicians}

    for technician in generate_technicians(rng, TARGET_TECHNICIANS):
        if len(technicians) >= TARGET_TECHNICIANS:
            break
        if technician.tech_id in existing_ids:
            continue
        technicians.append(technician)
        existing_ids.add(technician.tech_id)


def top_up_spare_stock(spare_stock, rng):
    for part_no, qty in generate_parts(rng, TARGET_PARTS):
        spare_stock.setdefault(part_no, qty)


def seed_data(seed: int | None = 42) -> dict[str, Any]:
    rng = random.Random(seed)

    assets = list(generate_assets(rng))
    technicians = list(generate_technicians(rng))
    stock = dict(generate_parts(rng))

    return {
        "assets": assets,
        "technicians": technicians,
        "stock": stock,
    }


def seed_json(seed: int | None = 42) -> dict[str, Any]:
    rng = random.Random(seed)
    (
        assets,
        requests,
        work_orders,
        technicians,
        part_issues,
        repair_records,
    ) = load_data()
    spare_stock = load_spare_stock()

    top_up_assets(assets, rng)
    top_up_technicians(technicians, rng)
    top_up_spare_stock(spare_stock, rng)

    save_data(
        assets,
        requests,
        work_orders,
        technicians,
        part_issues,
        repair_records,
        spare_stock=spare_stock,
    )

    return {
        "assets": assets,
        "requests": requests,
        "work_orders": work_orders,
        "technicians": technicians,
        "part_issues": part_issues,
        "repair_records": repair_records,
        "spare_stock": spare_stock,
    }


def main():
    data = seed_json()
    print(
        f"Seeded {len(data['assets'])} assets, "
        f"{len(data['technicians'])} technicians, "
        f"{len(data['spare_stock'])} parts."
    )


if __name__ == "__main__":
    main()
