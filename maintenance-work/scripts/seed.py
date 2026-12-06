import random
from datetime import datetime, timedelta

from storage import load_data, save_data, load_spare_stock
from intake.request import Assets, Requests
from intake.priority import calculate_priority, calculate_due_by
from workorders.lifecycle import WorkOrder
from workorders.dispatch import Technician
from workorders.repair import RepairRecord


random.seed(42)

BASE_DATE = datetime(2026, 12, 3, 12, 0)

SKILLS = [
    "electrical",
    "mechanical",
    "hydraulic",
    "instrumentation"
]

ZONES = ["ZONE-1", "ZONE-2", "ZONE-3"]

ENERGY_TYPES = [
    ["electrical"],
    ["mechanical"],
    ["hydraulic"],
    ["electrical", "mechanical"],
    []
]

CAUSE_CODES = [
    "MOTOR_FAILURE",
    "BEARING_WEAR",
    "HYDRAULIC_LEAK",
    "SENSOR_FAILURE",
    "ELECTRICAL_FAULT"
]

SPARE_PART_NUMBERS = [
    "PART-001",
    "PART-002",
    "PART-003",
    "PART-004",
    "PART-005",
    "PART-006",
    "PART-007",
    "PART-008",
    "PART-009",
    "PART-010",
    "PART-011",
    "PART-012"
]


def create_assets(assets):
    existing_ids = {asset.asset_id for asset in assets}

    for number in range(1, 41):
        asset_id = f"DEMO-A{number:03d}"

        if asset_id in existing_ids:
            continue

        asset = Assets(
            asset_id=asset_id,
            zone=ZONES[(number - 1) % 3],
            criticality=random.choice(["A", "B", "C"]),
            energy_types=random.choice(ENERGY_TYPES),
            cause_codes=CAUSE_CODES.copy()
        )

        assets.append(asset)
        existing_ids.add(asset_id)


def create_technicians(technicians):
    unique_technicians = {}

    for technician in technicians:
        if technician.tech_id in unique_technicians:
            if unique_technicians[technician.tech_id] != technician:
                raise ValueError(
                    f"Conflicting technician ID: {technician.tech_id}"
                )
            continue

        unique_technicians[technician.tech_id] = technician

    technicians[:] = list(unique_technicians.values())

    existing_ids = {technician.tech_id for technician in technicians}

    for number in range(1, 13):
        tech_id = f"TECH{number:03d}"

        if tech_id in existing_ids:
            continue

        technician = Technician(
            tech_id=tech_id,
            skills=random.sample(SKILLS, 2),
            zone=ZONES[(number - 1) % 3],
            shift=random.choice(["A", "B", "C"]),
            on_call=random.choice([True, False]),
            absent=False
        )

        technicians.append(technician)
        existing_ids.add(tech_id)


def create_spare_stock(spare_stock):
    if spare_stock:
        return

    for part_no in SPARE_PART_NUMBERS:
        spare_stock[part_no] = random.randint(5, 25)


def create_historical_breakdowns(
    assets,
    technicians,
    requests,
    work_orders,
    repair_records
):
    demo_requests = [
        request for request in requests
        if request.request_id.startswith("DEMO-REQ-")
    ]

    if demo_requests:
        if len(demo_requests) == 300:
            print("300 historical demo breakdowns already exist.")
            return

        raise ValueError(
            "Partial demo seed data found. "
            "Check maintenance_data.json before continuing."
        )

    for number in range(1, 301):

        if number in [1, 2]:
            asset = assets[0]
            cause_code = asset.cause_codes[0]

            if number == 1:
                created_at = BASE_DATE - timedelta(days=200)
            else:
                created_at = BASE_DATE - timedelta(days=180)

        else:
            asset = random.choice(assets)
            cause_code = random.choice(asset.cause_codes)

            days_ago = random.randint(1, 300)
            created_at = BASE_DATE - timedelta(days=days_ago)

        technician = random.choice(technicians)
        skill_required = random.choice(technician.skills)

        safety_impact = random.choice(
            ["none", "minor", "major"]
        )

        production_impact = random.choice(
            ["none", "partial", "line_down"]
        )

        priority = calculate_priority(
            safety_impact,
            production_impact,
            asset.criticality
        )

        request_id = f"DEMO-REQ-{number:03d}"
        wo_id = f"DEMO-WO-{number:03d}"

        request = Requests(
            request_id=request_id,
            asset_id=asset.asset_id,
            reported_by=f"DEMO-Operator-{number:03d}",
            symptom=f"Historical demo breakdown {number}",
            safety_impact=safety_impact,
            production_impact=production_impact,
            priority=priority,
            created_at=created_at
        )

        due_by = calculate_due_by(priority, created_at)

        started_at = created_at + timedelta(
            minutes=random.randint(10, 120)
        )

        downtime_min = random.randint(15, 240)

        completed_at = started_at + timedelta(
            minutes=downtime_min
        )

        closed_at = completed_at + timedelta(minutes=10)

        requires_lockout = any(
            energy in ["electrical", "mechanical", "hydraulic"]
            for energy in asset.energy_types
        )

        work_order = WorkOrder(
            wo_id=wo_id,
            request_id=request_id,
            asset_id=asset.asset_id,
            status="closed",
            skill_required=skill_required,
            technician_id=technician.tech_id,
            lock_out_confirmed=requires_lockout,
            lock_number=(
                f"DEMO-LOCK-{number:03d}"
                if requires_lockout
                else None
            ),
            due_by=due_by,
            started_at=started_at,
            completed_at=completed_at,
            closed_at=closed_at
        )

        repair_record = RepairRecord(
            wo_id=wo_id,
            cause_code=cause_code,
            action_taken="Demo maintenance repair completed",
            downtime_min=downtime_min,
            root_cause_text="Demo historical root cause",
            closed_by=technician.tech_id
        )

        requests.append(request)
        work_orders.append(work_order)
        repair_records.append(repair_record)


def main():
    (
        assets,
        requests,
        work_orders,
        technicians,
        part_issues,
        repair_records
    ) = load_data()

    spare_stock = load_spare_stock()

    create_assets(assets)
    create_technicians(technicians)

    create_historical_breakdowns(
        assets,
        technicians,
        requests,
        work_orders,
        repair_records
    )

    demo_asset_count = sum(
        asset.asset_id.startswith("DEMO-A")
        for asset in assets
    )

    if demo_asset_count != 40:
        raise ValueError(
            f"Expected 40 demo assets, found {demo_asset_count}"
        )

    if len(technicians) != 12:
        raise ValueError(
            f"Expected 12 unique technicians, found {len(technicians)}"
        )

    create_spare_stock(spare_stock)

    save_data(
        assets,
        requests,
        work_orders,
        technicians,
        part_issues,
        repair_records,
        spare_stock=spare_stock
    )

    print("\nDemo seed data created successfully!")
    print("Demo assets:", demo_asset_count)
    print("Total assets:", len(assets))
    print("Technicians:", len(technicians))

    print(
        "Historical demo breakdowns:",
        sum(
            request.request_id.startswith("DEMO-REQ-")
            for request in requests
        )
    )

    print("Total requests:", len(requests))
    print("Total work orders:", len(work_orders))
    print("Total repair records:", len(repair_records))


if __name__ == "__main__":
    main()