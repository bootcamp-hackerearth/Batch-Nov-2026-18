import random
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from typing import Any

from models import Asset, Technician

ZONES = [f"Zone {n}" for n in range(1, 6)]
CRITICALITIES = ["A", "B", "C"]
SKILLS = ["electrical", "mechanical", "hydraulic"]
CAUSE_CODES = [f"CAUSE-{n:02d}" for n in range(1, 11)]
SHIFTS = ["A", "B", "C"]


def generate_assets(rng, count=40):
    for n in range(1, count + 1):
        yield Asset(
            asset_id=f"A-{n:03d}",
            zone=rng.choice(ZONES),
            criticality=rng.choice(CRITICALITIES),
            energy_types=rng.sample(SKILLS, rng.randint(0, 2)),
            cause_codes=rng.sample(CAUSE_CODES, 3),
        )


def generate_technicians(rng, count=12):
    for n in range(1, count + 1):
        yield Technician(
            tech_id=f"T-{n:03d}",
            skills=rng.sample(SKILLS, rng.randint(1, 2)),
            zone=rng.choice(ZONES),
            shift=rng.choice(SHIFTS),
            on_call=rng.random() < 0.25,
        )


def generate_parts(rng, count=10):
    for n in range(1, count + 1):
        yield f"PART-{n:03d}", rng.randint(3, 20)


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


def main():
    data = seed_data()
    print(
        f"Seeded {len(data['assets'])} assets, "
        f"{len(data['technicians'])} technicians, "
        f"{len(data['stock'])} parts."
    )


if __name__ == "__main__":
    main()
