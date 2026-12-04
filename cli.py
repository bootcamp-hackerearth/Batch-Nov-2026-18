import argparse
from datetime import datetime, timedelta, timezone
import random
import sys

from exceptions import (
    LockoutRequiredError,
    NoTechnicianError,
    PartStockError,
    RepairRecordError,
)
from models import Asset, PartIssue, RepairRecord, Technician, WorkOrder
from scripts.seed import seed_data
from services import IntakeService, ReportService, SlaService, WorkOrderService


def section(title: str) -> None:
    print()
    print(title)
    print("-" * len(title))


def find_demo_setup(
    assets: list[Asset],
    technicians: list[Technician],
    rng: random.Random | None = None,
) -> tuple[Asset, Technician, str]:
    picker = rng or random.Random()
    preferred_matches: list[tuple[Asset, Technician, str]] = []
    fallback_matches: list[tuple[Asset, Technician, str]] = []

    for asset in assets:
        if not asset.energy_types:
            continue
        for technician in technicians:
            if technician.zone != asset.zone:
                continue
            matching_skills = set(asset.energy_types) & set(technician.skills)
            if matching_skills:
                preferred_matches.append(
                    (asset, technician, sorted(matching_skills)[0])
                )
            elif technician.skills:
                fallback_matches.append((asset, technician, technician.skills[0]))

    if preferred_matches:
        return picker.choice(preferred_matches)
    if fallback_matches:
        return picker.choice(fallback_matches)

    raise RuntimeError("seeded data has no usable asset/technician pair")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="maintenance-work",
        description="Run the MFG-CP-06 maintenance work order CLI demo.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional random seed for reproducible sample data.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args([] if argv is None else argv)
    rng = random.Random(args.seed)
    data = seed_data(seed=args.seed)
    assets = data["assets"]
    technicians = data["technicians"]
    stock = data["stock"]

    intake = IntakeService()
    work_orders = WorkOrderService()
    reports = ReportService()
    sla = SlaService()

    section("Seeded data")
    print(f"Assets: {len(assets)}")
    print(f"Technicians: {len(technicians)}")
    print(f"Parts in stock: {len(stock)}")

    asset, seed_technician, skill_required = find_demo_setup(
        assets,
        technicians,
        rng=rng,
    )
    print(
        f"Demo asset: {asset.asset_id} "
        f"({asset.zone}, criticality {asset.criticality})"
    )
    print(
        f"Seed technician: {seed_technician.tech_id} "
        f"({seed_technician.zone}, shift {seed_technician.shift})"
    )

    created_at = datetime.now(timezone.utc)

    section("T-01 - Intake and priority (F-01/F-02)")
    request = intake.create_request(
        asset_id=asset.asset_id,
        reported_by="Operator 1",
        symptom="Pump stopped and line is down",
        safety_impact="major",
        production_impact="line_down",
        criticality=asset.criticality,
        request_id="REQ-DEMO-001",
        created_at=created_at,
    )
    due_by = intake.calculate_due_by(request.priority, request.created_at)
    print(f"Request {request.request_id}: priority {request.priority}")
    print(f"Due by {due_by.isoformat()}")

    work_order = WorkOrder(
        wo_id="WO-DEMO-001",
        request_id=request.request_id,
        asset_id=asset.asset_id,
        status="new",
        skill_required=skill_required,
        technician_id=None,
        lock_out_confirmed=False,
        lock_number=None,
        due_by=due_by,
    )

    section("T-02 - Technician dispatch (F-04)")
    try:
        dispatched = work_orders.dispatch(
            technicians,
            [work_order],
            asset,
            skill_required,
            seed_technician.shift,
            request.priority,
        )
    except NoTechnicianError as error:
        print(f"Dispatch failed: {error}")
        return 1

    print(f"Selected technician: {dispatched.tech_id}")
    work_orders.assign(work_order, dispatched.tech_id)
    print(f"Assigned: status {work_order.status}")

    section("T-03 - Lock-out safety (F-05)")
    try:
        work_orders.start(work_order, asset)
    except LockoutRequiredError as error:
        print(f"Blocked before lock-out: {error}")

    work_orders.confirm_lockout(work_order, "LOCK-DEMO-001")
    print(f"Lock-out confirmed: {work_order.lock_number}")
    work_orders.start(work_order, asset)
    started_at_text = (
        work_order.started_at.isoformat()
        if work_order.started_at is not None
        else "unknown"
    )
    print(
        f"Work started: status {work_order.status}, "
        f"started at {started_at_text}"
    )

    section("T-08 - Parts consumption (F-06)")
    part_no = rng.choice([part for part, qty in stock.items() if qty >= 2])
    excess_part = PartIssue(
        id=99,
        wo_id=work_order.wo_id,
        part_no=part_no,
        qty=999,
        unit_cost=25.0,
    )
    try:
        work_orders.consume_parts(stock, [excess_part])
    except PartStockError as error:
        print(f"Blocked by stock check: {error}")

    parts_used = [
        PartIssue(
            id=1,
            wo_id=work_order.wo_id,
            part_no=part_no,
            qty=2,
            unit_cost=25.0,
        )
    ]
    print(f"Stock before: {part_no} = {stock[part_no]}")
    work_orders.request_parts(work_order)
    print(f"Waiting for parts: status {work_order.status}")
    work_orders.resume(work_order)
    print(f"Parts received: status {work_order.status}")
    print(
        f"Parts used: {parts_used[0].qty} x {part_no} "
        f"at {parts_used[0].unit_cost:.2f}"
    )

    section("T-04 - Repair closure (F-06/F-03)")
    work_orders.complete(work_order)
    print(f"Work completed: status {work_order.status}")

    try:
        work_orders.close(work_order, None, asset)
    except RepairRecordError as error:
        print(f"Blocked without repair record: {error}")

    repair_record = work_orders.close_work_order(
        work_order=work_order,
        asset=asset,
        priority=request.priority,
        cause_code=asset.cause_codes[0],
        action_taken="Replaced faulty pump seal",
        downtime_min=45,
        root_cause_text="Seal failed due to wear",
        closed_by=dispatched.tech_id,
        parts_used=parts_used,
        stock=stock,
    )
    print(
        f"Repair record {repair_record.wo_id}: "
        f"cause {repair_record.cause_code}, "
        f"downtime {repair_record.downtime_min} min"
    )
    closed_at_text = (
        work_order.closed_at.isoformat()
        if work_order.closed_at is not None
        else "unknown"
    )
    print(
        f"Closed: status {work_order.status}, "
        f"closed at {closed_at_text}"
    )
    print(f"Stock after: {part_no} = {stock[part_no]}")
    print(
        f"Parts cost charged to {work_order.wo_id}: "
        f"{work_order.parts_cost:.2f}"
    )

    history_closed_at = created_at - timedelta(days=10)
    history_work_order = WorkOrder(
        wo_id="WO-DEMO-000",
        request_id="REQ-DEMO-000",
        asset_id=asset.asset_id,
        status="closed",
        skill_required=skill_required,
        technician_id=dispatched.tech_id,
        lock_out_confirmed=True,
        lock_number="LOCK-DEMO-000",
        due_by=history_closed_at,
        closed_at=history_closed_at,
    )
    history_record = RepairRecord(
        wo_id=history_work_order.wo_id,
        cause_code=repair_record.cause_code,
        action_taken="Temporary seal repair",
        downtime_min=60,
        root_cause_text="Seal wear",
        closed_by=dispatched.tech_id,
    )

    section("T-05 - Mean time to repair (F-07)")
    mttr = reports.mttr(
        [history_work_order, work_order],
        [history_record, repair_record],
        [asset],
        created_at - timedelta(days=30),
        created_at + timedelta(days=1),
    )
    print(f"MTTR for {asset.asset_id}: {mttr:.1f} minutes")

    section("T-06 - Repeat failures (F-07)")
    repeats = reports.repeat_failures(
        [history_work_order, work_order],
        [history_record, repair_record],
    )
    print(f"Repeat failures detected: {len(repeats)}")
    for repeat in repeats:
        print(f"  {repeat.wo_id} on cause {repeat.cause_code}")

    section("T-07 - SLA monitoring (F-08)")
    sla_request = intake.create_request(
        asset_id=asset.asset_id,
        reported_by="Operator 2",
        symptom="Pump overheating",
        safety_impact="major",
        production_impact="none",
        criticality=asset.criticality,
        request_id="REQ-DEMO-SLA",
        created_at=created_at,
    )
    sla_work_order = WorkOrder(
        wo_id="WO-DEMO-SLA",
        request_id=sla_request.request_id,
        asset_id=asset.asset_id,
        status="new",
        skill_required=skill_required,
        technician_id=None,
        lock_out_confirmed=False,
        lock_number=None,
        due_by=intake.calculate_due_by(
            sla_request.priority,
            created_at,
        ),
    )
    for elapsed_minutes in (30, 120):
        notifications = sla.monitor(
            [sla_work_order],
            [sla_request],
            now=created_at + timedelta(minutes=elapsed_minutes),
        )
        print(f"After {elapsed_minutes} minutes:")
        for notification in notifications:
            print(
                f"  level {notification['level']} "
                f"{notification['priority']}: "
                f"{notification['message']}"
            )
        if not notifications:
            print("  no notification")

    print()
    print("Demo complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
