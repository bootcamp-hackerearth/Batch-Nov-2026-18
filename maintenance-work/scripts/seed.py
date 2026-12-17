import os
import random
import sys
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api import create_app
from api.db import db
from api.models import Asset, BreakdownRequest, RepairRecord, Technician, WorkOrder
from intake.priority import calculate_due_by, calculate_priority

ZONES = ["Z1", "Z2", "Z3"]
CRITICALITIES = ["A", "B", "C"]
ENERGY_POOL = ["electrical", "mechanical", "hydraulic"]
SKILLS = ["electrical", "mechanical", "hydraulic", "instrumentation"]
CAUSE_CODES = ["BEARING", "BELT", "SEAL", "OVERHEAT", "SENSOR", "VALVE"]
SAFETY_IMPACTS = ["none", "minor", "major"]
PRODUCTION_IMPACTS = ["none", "partial", "line_down"]
SHIFTS = ["A", "B", "C"]


def seed(app=None):
    rng = random.Random(42)
    app = app or create_app()

    with app.app_context():
        if Asset.query.first():
            print("Database already seeded.")
            return

        assets = [
            Asset(
                asset_id="A-01",
                zone="Z1",
                criticality="B",
                energy_types=["mechanical"],
                cause_codes=["BEARING", "BELT", "SEAL"],
            )
        ]
        for i in range(2, 41):
            energies = rng.sample(ENERGY_POOL, k=rng.randint(1, 2))
            causes = rng.sample(CAUSE_CODES, k=3)
            assets.append(
                Asset(
                    asset_id=f"A-{i:02d}",
                    zone=ZONES[(i - 1) % 3],
                    criticality=rng.choice(CRITICALITIES),
                    energy_types=energies,
                    cause_codes=causes,
                )
            )
        db.session.add_all(assets)

        technicians = []
        for i in range(1, 13):
            primary_skill = SKILLS[(i - 1) % len(SKILLS)]
            extra_skill = rng.choice(SKILLS)
            tech_skills = sorted({primary_skill, extra_skill}) if i > 2 else [primary_skill]
            technicians.append(
                Technician(
                    tech_id=f"T-{i:02d}",
                    skills=tech_skills,
                    zone=ZONES[(i - 1) % 3],
                    shift=SHIFTS[(i - 1) % 3],
                    on_call=(i % 4 == 0),
                )
            )
        db.session.add_all(technicians)
        db.session.flush()

        now = datetime.now(timezone.utc).replace(tzinfo=None)
        for i in range(300):
            asset = rng.choice(assets)
            tech = rng.choice(technicians)
            safety = rng.choices(SAFETY_IMPACTS, weights=[6, 3, 1])[0]
            prod = rng.choices(PRODUCTION_IMPACTS, weights=[5, 3, 2])[0]
            priority = calculate_priority(safety, prod, asset.criticality)

            created_at = now - timedelta(days=rng.randint(0, 60), hours=rng.randint(0, 23))
            due_by = calculate_due_by(created_at, priority)
            downtime_min = rng.randint(15, 180)
            started_at = created_at + timedelta(minutes=rng.randint(5, 25))
            completed_at = started_at + timedelta(minutes=downtime_min)
            closed_at = completed_at + timedelta(minutes=5)

            req_id = str(uuid.UUID(int=rng.getrandbits(128)))
            wo_id = str(uuid.UUID(int=rng.getrandbits(128)))

            db.session.add(
                BreakdownRequest(
                    request_id=req_id,
                    asset_id=asset.asset_id,
                    reported_by=f"op{(i % 10) + 1}",
                    symptom=f"Historical fault #{i + 1} on {asset.asset_id}",
                    safety_impact=safety,
                    production_impact=prod,
                    priority=priority,
                    created_at=created_at,
                )
            )
            db.session.add(
                WorkOrder(
                    wo_id=wo_id,
                    request_id=req_id,
                    asset_id=asset.asset_id,
                    status="closed",
                    skill_required=asset.energy_types[0],
                    technician_id=tech.tech_id,
                    lock_out_confirmed=True,
                    lock_number=f"LOTO-{i + 1:03d}",
                    due_by=due_by,
                    started_at=started_at,
                    completed_at=completed_at,
                    closed_at=closed_at,
                )
            )
            db.session.add(
                RepairRecord(
                    wo_id=wo_id,
                    cause_code=rng.choice(asset.cause_codes),
                    action_taken="Replaced faulty component and tested",
                    downtime_min=downtime_min,
                    root_cause_text="Component wear" if priority in {"P1", "P2"} else None,
                    closed_by=tech.tech_id,
                )
            )

        db.session.commit()
        print("Seeded 40 assets, 12 technicians, and 300 historical breakdowns.")


if __name__ == "__main__":
    seed()
