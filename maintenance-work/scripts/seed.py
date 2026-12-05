from datetime import datetime, timedelta, timezone
import random

from models import Asset, Technician

ZONES = ["Zone-A", "Zone-B", "Zone-C"]
CRITICALITIES = ["A", "B", "C"]
ENERGY_OPTIONS = [
    ["electrical"],
    ["mechanical"],
    ["hydraulic"],
    ["electrical", "mechanical"],
]
CAUSE_CODES = ["BEARING_WEAR", "OVERHEAT", "BELT_SLIP", "SENSOR_FAULT", "LEAK"]
SKILLS = ["electrical", "mechanical", "hydraulic", "instrumentation"]
SHIFTS = ["A", "B", "C"]


def _cycle_item(items, index):
    """Select an item from a sequence in round-robin order for a 1-based index."""
    return items[(index - 1) % len(items)]


def seed_assets(count=40, seed=42):
    """Create 40 plant assets across 3 zones (TDD Section 20)."""
    rng = random.Random(seed)
    seeded_assets = []
    for i in range(1, count + 1):
        asset_class = "conveyor" if i % 2 == 0 else "press"
        seeded_assets.append(
            Asset(
                asset_id=f"AST-{i:03d}",
                zone=_cycle_item(ZONES, i),
                criticality=rng.choice(CRITICALITIES),
                energy_types=list(rng.choice(ENERGY_OPTIONS)),
                cause_codes=rng.sample(CAUSE_CODES, k=3),
                asset_class=asset_class,
            )
        )
    return seeded_assets


def seed_technicians(count=12, seed=42):
    """Create 12 technicians across shifts A/B/C and 3 zones (TDD Section 20)."""
    rng = random.Random(seed)
    seeded_techs = []
    for i in range(1, count + 1):
        tech_skills = rng.sample(SKILLS, k=2)
        seeded_techs.append(
            Technician(
                tech_id=f"TECH-{i:02d}",
                skills=tech_skills,
                zone=_cycle_item(ZONES, i),
                shift=_cycle_item(SHIFTS, i),
                on_call=(i % 3 == 0),
            )
        )
    return seeded_techs


def generate_breakdowns(assets, count=300, seed=42):
    """Yield 300 historical breakdown records lazily using a generator."""
    rng = random.Random(seed)
    base_time = datetime(2026, 11, 1, 8, 0, tzinfo=timezone.utc)
    safety_levels = ["none", "minor", "major"]
    prod_levels = ["none", "partial", "line_down"]

    for i in range(1, count + 1):
        asset = rng.choice(assets)
        created_at = base_time + timedelta(hours=i * 2)
        record = {
            "seq": i,
            "asset_id": asset.asset_id,
            "reported_by": f"op_{(i % 10) + 1}",
            "symptom": f"Fault #{i} on {asset.asset_id}",
            "safety_impact": rng.choice(safety_levels),
            "production_impact": rng.choice(prod_levels),
            "cause_code": rng.choice(asset.cause_codes),
            "downtime_min": rng.randint(15, 180),
            "created_at": created_at,
        }
        yield record


def generate_seed_data(seed=42, asset_count=40, tech_count=12):
    """Return deterministic (assets, technicians) tuple for the given seed."""
    return (
        seed_assets(count=asset_count, seed=seed),
        seed_technicians(count=tech_count, seed=seed),
    )