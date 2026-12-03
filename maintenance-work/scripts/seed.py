from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
import random
from typing import Any

from models import Asset, Technician

ZONES = ['Zone-A', 'Zone-B', 'Zone-C']
CRITICALITIES = ['A', 'B', 'C']
ENERGY_OPTIONS = [['electrical'], ['mechanical'], ['hydraulic'], ['electrical', 'mechanical']]
CAUSE_CODES = ['BEARING_WEAR', 'OVERHEAT', 'BELT_SLIP', 'SENSOR_FAULT', 'LEAK']
SKILLS = ['electrical', 'mechanical', 'hydraulic', 'instrumentation']
SHIFTS = ['A', 'B', 'C']


def seed_assets(count: int = 40, seed: int = 42) -> list[Asset]:
    """Create 40 plant assets across 3 zones (TDD Section 20)."""
    rng = random.Random(seed)
    assets: list[Asset] = []
    for i in range(1, count + 1):
        assets.append(
            Asset(
                asset_id=f'AST-{i:03d}',
                zone=ZONES[(i - 1) % len(ZONES)],
                criticality=rng.choice(CRITICALITIES),
                energy_types=list(rng.choice(ENERGY_OPTIONS)),
                cause_codes=rng.sample(CAUSE_CODES, k=3),
                asset_class='conveyor' if i % 2 == 0 else 'press',
            )
        )
    return assets


def seed_technicians(count: int = 12, seed: int = 42) -> list[Technician]:
    """Create 12 technicians across shifts A/B/C and 3 zones (TDD Section 20)."""
    rng = random.Random(seed)
    technicians: list[Technician] = []
    for i in range(1, count + 1):
        tech_skills = rng.sample(SKILLS, k=2)
        technicians.append(
            Technician(
                tech_id=f'TECH-{i:02d}',
                skills=tech_skills,
                zone=ZONES[(i - 1) % len(ZONES)],
                shift=SHIFTS[(i - 1) % len(SHIFTS)],
                on_call=(i % 3 == 0),
            )
        )
    return technicians


def generate_breakdowns(
    assets: list[Asset],
    count: int = 300,
    seed: int = 42,
) -> Iterator[dict[str, Any]]:
    """Yield 300 historical breakdown records lazily using a generator."""
    rng = random.Random(seed)
    base_time = datetime(2026, 11, 1, 8, 0, tzinfo=timezone.utc)
    safety_levels = ['none', 'minor', 'major']
    prod_levels = ['none', 'partial', 'line_down']

    for i in range(1, count + 1):
        asset = rng.choice(assets)
        created_at = base_time + timedelta(hours=i * 2)
        yield {
            'seq': i,
            'asset_id': asset.asset_id,
            'reported_by': f'op_{(i % 10) + 1}',
            'symptom': f'Fault #{i} on {asset.asset_id}',
            'safety_impact': rng.choice(safety_levels),
            'production_impact': rng.choice(prod_levels),
            'cause_code': rng.choice(asset.cause_codes),
            'downtime_min': rng.randint(15, 180),
            'created_at': created_at,
        }
