import random
from datetime import datetime, timedelta

from api.database import SessionLocal
from api.models import Asset, BreakdownRequest, RepairRecord, Technician, WorkOrder
from intake.priority import calculate_priority


TOTAL_TARGET = 300

SYMPTOMS = [
    "Machine not starting",
    "Unusual noise during operation",
    "Overheating issue",
    "Leakage detected",
    "Vibration above normal levels",
    "Pressure drop observed",
    "Electrical short circuit",
    "Sensor malfunction",
    "Motor not reaching full speed",
    "Hydraulic pressure low",
]

ACTIONS = [
    "Replaced bearing",
    "Cleaned and inspected motor",
    "Replaced seal and gasket",
    "Recharged hydraulic fluid",
    "Tightened electrical connections",
    "Replaced faulty sensor",
    "Lubricated moving parts",
    "Reset motor overload protector",
    "Replaced pressure valve",
    "Aligned drive belt",
]

ROOT_CAUSES = [
    "Wear and tear on bearing",
    "Insufficient lubrication",
    "Electrical short circuit",
    "Seal degradation",
    "Contaminated hydraulic fluid",
    "Sensor calibration drift",
    "Loose mounting bolts",
    "Motor winding failure",
]


def seed_breakdowns():
    random.seed(42)

    with SessionLocal() as session:
        assets = session.query(Asset).all()

        if not assets:
            print("No assets found. Run seed_assets() first.")
            return

        technicians = session.query(Technician).all()

        existing_count = session.query(BreakdownRequest).count()
        needed = TOTAL_TARGET - existing_count

        if needed <= 0:
            print(
                f"{existing_count} breakdown requests already exist. "
                f"Target of {TOTAL_TARGET} reached."
            )
            return

        created = 0

        # --- Repeat-failure data: same asset, same cause code, within 30 days ---
        repeat_count = min(3, needed)
        if repeat_count >= 2:
            repeat_asset = assets[0]
            cause_code = repeat_asset.cause_codes[0]

            base_date = datetime(2026, 11, 1, 8, 0, 0)

            for i in range(repeat_count):
                safety_impact = "none"
                production_impact = "none"
                priority = calculate_priority(
                    safety_impact, production_impact, repeat_asset.criticality
                )

                created_at = base_date + timedelta(days=i * 5, hours=i)

                breakdown = BreakdownRequest(
                    asset_id=repeat_asset.asset_id,
                    reported_by="Operator",
                    symptom=random.choice(SYMPTOMS),
                    safety_impact=safety_impact,
                    production_impact=production_impact,
                    priority=priority,
                    created_at=created_at,
                )
                session.add(breakdown)
                session.flush()

                started_at = created_at + timedelta(hours=2)
                completed_at = started_at + timedelta(hours=4)
                closed_at = completed_at + timedelta(minutes=30)

                tech_id = (
                    technicians[i % len(technicians)].tech_id
                    if technicians
                    else None
                )

                work_order = WorkOrder(
                    request_id=breakdown.request_id,
                    asset_id=repeat_asset.asset_id,
                    status="closed",
                    skill_required=random.choice(
                        ["electrical", "mechanical", "hydraulic"]
                    ),
                    technician_id=tech_id,
                    lock_out_confirmed=True,
                    lock_number=f"LOCK-{i:03d}",
                    due_by=created_at + timedelta(hours=8),
                    started_at=started_at,
                    completed_at=completed_at,
                    closed_at=closed_at,
                    action_taken=random.choice(ACTIONS),
                )
                session.add(work_order)
                session.flush()

                root_cause = (
                    random.choice(ROOT_CAUSES)
                    if priority in ("P1", "P2")
                    else None
                )

                repair = RepairRecord(
                    wo_id=work_order.wo_id,
                    cause_code=cause_code,
                    action_taken=work_order.action_taken,
                    downtime_min=random.randint(30, 240),
                    root_cause_text=root_cause,
                    closed_by=tech_id or "SYSTEM",
                )
                session.add(repair)

                created += 1

        # --- Remaining breakdowns ---
        remaining = needed - created

        for i in range(remaining):
            asset = random.choice(assets)
            cause_code = random.choice(asset.cause_codes)

            safety_impact = random.choice(["none", "minor", "major"])
            production_impact = random.choice(["none", "partial", "line_down"])
            priority = calculate_priority(
                safety_impact, production_impact, asset.criticality
            )

            created_at = datetime(2026, 11, 1, 8, 0, 0) + timedelta(
                days=random.randint(0, 60),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59),
            )

            breakdown = BreakdownRequest(
                asset_id=asset.asset_id,
                reported_by="Operator",
                symptom=random.choice(SYMPTOMS),
                safety_impact=safety_impact,
                production_impact=production_impact,
                priority=priority,
                created_at=created_at,
            )
            session.add(breakdown)
            session.flush()

            status = random.choice(
                ["new", "new", "assigned", "in_progress", "completed", "closed"]
            )

            tech_id = (
                technicians[random.randint(0, len(technicians) - 1)].tech_id
                if technicians
                else None
            )

            work_order = WorkOrder(
                request_id=breakdown.request_id,
                asset_id=asset.asset_id,
                status=status,
                skill_required=random.choice(
                    ["electrical", "mechanical", "hydraulic"]
                ),
                technician_id=tech_id,
                lock_out_confirmed=random.choice([True, False]),
                lock_number=None,
                due_by=created_at + timedelta(hours=8),
            )
            session.add(work_order)
            session.flush()

            if status in ("in_progress", "completed", "closed"):
                work_order.started_at = created_at + timedelta(hours=1)
            if status in ("completed", "closed"):
                work_order.completed_at = work_order.started_at + timedelta(hours=3)
            if status == "closed":
                work_order.closed_at = work_order.completed_at + timedelta(minutes=30)
                work_order.action_taken = random.choice(ACTIONS)

                root_cause = (
                    random.choice(ROOT_CAUSES)
                    if priority in ("P1", "P2")
                    else None
                )

                repair = RepairRecord(
                    wo_id=work_order.wo_id,
                    cause_code=cause_code,
                    action_taken=work_order.action_taken,
                    downtime_min=random.randint(30, 240),
                    root_cause_text=root_cause,
                    closed_by=tech_id or "SYSTEM",
                )
                session.add(repair)

            created += 1

        session.commit()
        print(f"{created} breakdown requests seeded.")


if __name__ == "__main__":
    seed_breakdowns()
