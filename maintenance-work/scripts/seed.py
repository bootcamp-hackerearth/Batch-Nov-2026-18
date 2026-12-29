# scripts/seed.py: Generates realistic sample Assets, Technicians, and historical BreakdownRequests.
# Used to populate the interactive CLI and test suite with deterministic seed data.
from datetime import datetime, timedelta, timezone
import random

from models import Asset, Technician

ZONES = ['Zone-A', 'Zone-B', 'Zone-C']
CRITICALITIES = ['A', 'B', 'C']
ENERGY_OPTIONS = [['electrical'], ['mechanical'], ['hydraulic'], ['electrical', 'mechanical']]
CAUSE_CODES = ['BEARING_WEAR', 'OVERHEAT', 'BELT_SLIP', 'SENSOR_FAULT', 'LEAK']
SKILLS = ['electrical', 'mechanical', 'hydraulic', 'instrumentation']
SHIFTS = ['A', 'B', 'C']


def seed_assets(count=40, seed=42):
    """Create 40 plant assets across 3 zones (TDD Section 20)."""
    rng = random.Random(seed)
    assets = []
    for i in range(1, count + 1):
        if i % 2 == 0:
            asset_class = 'conveyor'
        else:
            asset_class = 'press'
        assets.append(
            Asset(
                asset_id=f'AST-{i:03d}',
                zone=ZONES[(i - 1) % len(ZONES)],
                criticality=rng.choice(CRITICALITIES),
                energy_types=list(rng.choice(ENERGY_OPTIONS)),
                cause_codes=rng.sample(CAUSE_CODES, k=3),
                asset_class=asset_class,
            )
        )
    return assets


def seed_technicians(count=12, seed=42):
    """Create 12 technicians across shifts A/B/C and 3 zones (TDD Section 20)."""
    rng = random.Random(seed)
    technicians = []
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


def generate_breakdowns(assets, count=300, seed=42):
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

# End of scripts/seed.py: Exports seed_assets(), seed_technicians(), seed_database(), and generate_breakdowns().


def seed_spare_stock_items():
    """Return initial spare_stock rows aligned with POD 18 schema & tests."""
    from decimal import Decimal

    items = []
    for num in range(1, 11):
        items.append({
            'part_no': f'PART-{num:03d}',
            'stock_qty': 15,
            'unit_cost': Decimal(f'{15 + num * 2}.50'),
        })
    fixed_parts = [
        ('BRG-204', 20, Decimal('45.50')),
        ('BRG-6205', 20, Decimal('60.00')),
        ('SEAL-01', 20, Decimal('18.00')),
        ('BLT-1', 20, Decimal('28.50')),
        ('FUSE-10A', 20, Decimal('12.50')),
    ]
    for part_no, stock_qty, unit_cost in fixed_parts:
        items.append({'part_no': part_no, 'stock_qty': stock_qty, 'unit_cost': unit_cost})
    return items


def seed_database(session_factory) -> tuple[int, int]:
    """Idempotently load the 40 assets, 12 technicians, and spare_stock into the configured database."""
    from db_models import AssetModel, SpareStockModel, TechnicianModel

    assets = seed_assets()
    techs = seed_technicians()
    parts = seed_spare_stock_items()
    with session_factory() as db:
        for a in assets:
            db.merge(
                AssetModel(
                    asset_id=a.asset_id,
                    zone=a.zone,
                    criticality=a.criticality,
                    asset_class=a.asset_class,
                    energy_types=a.energy_types,
                    cause_codes=a.cause_codes,
                )
            )
        for t in techs:
            db.merge(
                TechnicianModel(
                    tech_id=t.tech_id,
                    skills=t.skills,
                    zone=t.zone,
                    shift=t.shift,
                    on_call=t.on_call,
                    absent=t.absent,
                )
            )
        for p in parts:
            existing = db.get(SpareStockModel, p['part_no'])
            if existing is None:
                db.add(
                    SpareStockModel(
                        part_no=p['part_no'],
                        stock_qty=p['stock_qty'],
                        unit_cost=p['unit_cost'],
                    )
                )
        db.commit()
    return len(assets), len(techs)
