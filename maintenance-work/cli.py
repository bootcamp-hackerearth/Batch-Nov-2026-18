from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

# Ensure maintenance-work/ is on sys.path whether run directly or via -m
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from errors import MaintenanceError
from intake.request import create_breakdown_request
from models import RepairRecord, SparePart
from reports.mttr import calculate_mttr
from reports.repeats import find_repeat_failures
from scripts.seed import generate_breakdowns, seed_assets, seed_technicians
from sla.monitor import check_p1_sla
from workorders.dispatch import assign_technician
from workorders.lockout import start_work
from workorders.parts import issue_part
from workorders.repair import close_work_order, complete_work_order


def run_demo() -> int:
    """Run a simple end-to-end Sprint 1 walkthrough for MFG-CP-06."""
    assets = seed_assets()
    technicians = seed_technicians()
    sample_batch = list(generate_breakdowns(assets, count=5))
    print(f'Seeded {len(assets)} assets, {len(technicians)} technicians, sample batch={len(sample_batch)}')

    asset = assets[0]
    now = datetime(2026, 12, 3, 9, 0, tzinfo=timezone.utc)

    try:
        req, wo = create_breakdown_request(
            asset=asset,
            reported_by='operator_1',
            symptom='Main motor overheating on press line',
            safety_impact='major',
            production_impact='none',
            skill_required=technicians[0].skills[0],
            created_at=now,
        )
        print('Created:', req, '->', wo)

        # Check SLA after 35 minutes before starting work
        alerts = check_p1_sla([wo], now=now + timedelta(minutes=35))
        print('SLA alerts:', alerts)

        tech = assign_technician(wo, asset, technicians, open_work_orders={}, current_shift=technicians[0].shift)
        print('Assigned:', tech)

        start_work(wo, asset, lock_out_confirmed=True, lock_number='LOTO-101', now=now + timedelta(minutes=40))
        part = SparePart(part_no='BRG-204', stock_qty=10, unit_cost=45.0)
        issue = issue_part(1, wo, part, qty=2)
        print('Issued part:', issue, '| remaining stock:', part.stock_qty, '| parts_cost:', wo.parts_cost)

        complete_work_order(wo, action_taken='Replaced worn bearing and cooled motor', now=now + timedelta(minutes=90))
        repair = RepairRecord(
            wo_id=wo.wo_id,
            cause_code=asset.cause_codes[0],
            action_taken='Replaced worn bearing',
            downtime_min=50,
            closed_by=tech.tech_id,
            root_cause_text='Lack of lubrication',
        )
        close_work_order(wo, asset, repair, now=now + timedelta(minutes=95))
        print('Closed:', wo)
        print('MTTR:', calculate_mttr([wo], [repair]))
        print('Repeats:', find_repeat_failures([wo], [repair]))
        return 0
    except MaintenanceError as e:
        print(f'error: {e}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(run_demo())
