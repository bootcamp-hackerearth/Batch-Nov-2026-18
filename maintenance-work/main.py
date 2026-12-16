"""Interactive CLI menu for MFG-CP-06 (run: python main.py)."""

from datetime import datetime, timezone
from functools import wraps
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from errors import MaintenanceError
from intake.priority import VALID_PRIORITIES, update_priority
from intake.request import (
    MAX_SYMPTOM_LENGTH,
    VALID_CRITICALITIES,
    VALID_PRODUCTION_IMPACTS,
    VALID_SAFETY_IMPACTS,
    VALID_SKILLS,
    create_breakdown_request,
)
from models import Asset, RepairRecord, SparePart
from reports.mttr import calculate_mttr, save_report_json
from reports.repeats import find_repeat_failures
from scripts.seed import seed_assets, seed_technicians
from sla.monitor import check_p1_sla
from workorders.dispatch import assign_technician
from workorders.lockout import ENERGY_ISOLATION_TYPES, requires_lockout, start_work
from workorders.parts import issue_part, receive_parts, request_parts
from workorders.repair import close_work_order, complete_work_order


def safe_action(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (MaintenanceError, ValueError) as exc:
            print(f'  [ERROR] {exc}')
        return None
    return wrapper


def prompt(label, default=None):
    suffix = f' [{default}]' if default is not None else ''
    val = input(f'  {label}{suffix}: ').strip()
    return default if not val and default is not None else val


def prompt_text(label, default=None, max_len=None):
    while True:
        val = prompt(label, default)
        if not val:
            print(f'  [ERROR] {label} cannot be empty')
        elif max_len and len(val) > max_len:
            print(f'  [ERROR] {label} exceeds {max_len} characters')
        else:
            return val


def prompt_choice(label, valid, default=None, upper=False):
    while True:
        val = prompt(label, default)
        val = val.upper() if upper else val.lower()
        if val in valid:
            return val
        print(f'  [ERROR] invalid {label.split("(")[0].strip()}: {val!r} (choose: {", ".join(sorted(valid))})')


def prompt_int(label, min_val=0):
    while True:
        raw = prompt(label)
        try:
            num = int(raw)
        except ValueError:
            print('  [ERROR] please enter a whole integer')
            continue
        if num < min_val:
            print(f'  [ERROR] value must be {min_val} or more')
            continue
        return num


def prompt_energies():
    while True:
        raw = prompt('Energy types (electrical/mechanical/hydraulic/none)', 'mechanical')
        items = [e.strip().lower() for e in raw.split(',') if e.strip()]
        if items == ['none'] or not items:
            return []
        if bad := [e for e in items if e not in ENERGY_ISOLATION_TYPES]:
            print(f'  [ERROR] invalid energy type(s): {", ".join(bad)}')
            continue
        return items


def prompt_causes():
    while True:
        causes = [c.strip().upper() for c in prompt('Cause codes', 'OVERHEAT,BEARING_WEAR').split(',') if c.strip()]
        if causes:
            return causes
        print('  [ERROR] enter at least one cause code')


def pick_wo(state, allowed=None):
    wos = [w for w in state['work_orders'].values() if allowed is None or w.status in allowed]
    if not wos:
        print('  No matching work orders.')
        return None
    for i, wo in enumerate(wos, 1):
        print(f'  {i}. {wo.wo_id[:8]} | {wo.asset_id} | {wo.status} | {wo.priority} | tech={wo.technician_id}')
    sel = prompt('Select number or ID prefix')
    if sel.isdigit() and 1 <= int(sel) <= len(wos):
        return wos[int(sel) - 1]
    return next((w for w in wos if w.wo_id.startswith(sel)), None)


@safe_action
def action_log_breakdown(state):
    asset_id = prompt_text('Asset ID', 'AST-001').upper()
    asset = state['assets'].get(asset_id) or Asset(
        asset_id,
        prompt_text('Zone', 'Zone-A'),
        prompt_choice('Criticality (A/B/C)', VALID_CRITICALITIES, 'B', upper=True),
        prompt_energies(),
        prompt_causes(),
    )
    req, wo = create_breakdown_request(
        asset=asset,
        reported_by=prompt_text('Reported by'),
        symptom=prompt_text('Symptom (<=500 chars)', max_len=MAX_SYMPTOM_LENGTH),
        safety_impact=prompt_choice('Safety impact (none/minor/major)', VALID_SAFETY_IMPACTS, 'none'),
        production_impact=prompt_choice('Production impact (none/partial/line_down)', VALID_PRODUCTION_IMPACTS, 'none'),
        skill_required=prompt_choice('Skill (electrical/mechanical/hydraulic/instrumentation)', VALID_SKILLS, 'mechanical'),
        created_at=datetime.now(timezone.utc),
    )
    state['assets'][asset_id] = asset
    state['work_orders'][wo.wo_id] = wo
    print(f'  [OK] {req.priority} | WO={wo.wo_id[:8]} | due={wo.due_by:%Y-%m-%d %H:%M UTC}')


@safe_action
def action_dispatch(state):
    if not (wo := pick_wo(state, {'new'})):
        return
    shift = prompt_choice('Shift (A/B/C)', {'A', 'B', 'C'}, 'A', upper=True)
    tech = assign_technician(wo, state['assets'][wo.asset_id], state['technicians'], state['open_work_orders'], shift)
    print(f'  [OK] Assigned {tech.tech_id} | status={wo.status}')


@safe_action
def action_start_work(state):
    if not (wo := pick_wo(state, {'assigned'})):
        return
    asset = state['assets'][wo.asset_id]
    if requires_lockout(asset):
        ans = prompt_choice('Lock-out confirmed? (yes/no)', {'y', 'yes', 'n', 'no'}, 'yes')
        if ans in {'n', 'no'}:
            start_work(wo, asset, lock_out_confirmed=False, lock_number=None)
            return
        confirmed, lock_no = True, prompt_text('Lock number')
    else:
        confirmed, lock_no = False, None
    start_work(wo, asset, lock_out_confirmed=confirmed, lock_number=lock_no, now=datetime.now(timezone.utc))
    print(f'  [OK] Started | status={wo.status} | lock={wo.lock_number}')


@safe_action
def action_parts(state):
    if not (wo := pick_wo(state, {'in_progress', 'waiting_parts'})):
        return
    sub = prompt_choice('1=Pause waiting_parts | 2=Issue part | 3=Resume', {'1', '2', '3'}, '2')
    if sub == '1':
        print(f'  [OK] Status={request_parts(wo).status}')
    elif sub == '3':
        print(f'  [OK] Status={receive_parts(wo).status}')
    elif sub == '2':
        for pno, sp in state['parts'].items():
            print(f'    {pno}: stock={sp.stock_qty}, cost={sp.unit_cost:.2f}')
        part_no = prompt_choice('Part number', set(state['parts']), 'BRG-204', upper=True)
        qty = prompt_int('Quantity', min_val=1)
        issue = issue_part(len(state['part_issues']) + 1, wo, state['parts'][part_no], qty)
        state['part_issues'].append(issue)
        print(f'  [OK] Issued {issue.part_no} x{issue.qty} | parts_cost={wo.parts_cost:.2f}')


@safe_action
def action_complete_and_close(state):
    if not (wo := pick_wo(state, {'in_progress', 'completed'})):
        return
    asset = state['assets'][wo.asset_id]
    if wo.status == 'in_progress':
        complete_work_order(wo, prompt_text('Action taken'), now=datetime.now(timezone.utc))
    print(f'  Valid causes: {asset.cause_codes}')
    cause = prompt_choice('Cause code', set(asset.cause_codes), upper=True)
    downtime = prompt_int('Downtime (min >= 0)', min_val=0)
    closed_by = prompt_text('Closed by', wo.technician_id or 'TECH-01')
    root_cause = (
        prompt_text(f'Root cause (required for {wo.priority})')
        if wo.priority in {'P1', 'P2'}
        else prompt('Root cause (optional)') or None
    )
    rec = RepairRecord(wo.wo_id, cause, wo.action_taken or 'Repair completed', downtime, closed_by, root_cause)
    close_work_order(wo, asset, rec, now=datetime.now(timezone.utc))
    state['repair_records'].append(rec)
    if wo.technician_id and state['open_work_orders'].get(wo.technician_id, 0) > 0:
        state['open_work_orders'][wo.technician_id] -= 1
    print(f'  [OK] Closed {wo.wo_id[:8]}')


@safe_action
def action_update_priority(state):
    if not (wo := pick_wo(state)):
        return
    if wo.status == 'closed':
        update_priority(wo, wo.priority)
    role = prompt_choice('Your role (technician/supervisor)', {'technician', 'supervisor'})
    if role != 'supervisor':
        update_priority(wo, wo.priority, role=role)
    new_prio = prompt_choice('New priority (P1-P4)', VALID_PRIORITIES, upper=True)
    update_priority(wo, new_prio, role=role)
    print(f'  [OK] Priority={wo.priority} | due={wo.due_by}')


@safe_action
def action_reports_and_sla(state):
    wos, recs, assets = list(state['work_orders'].values()), state['repair_records'], list(state['assets'].values())
    mttr = calculate_mttr(wos, recs, assets=assets)
    print(f'  P1 SLA Alerts : {check_p1_sla(wos, now=datetime.now(timezone.utc))}')
    print(f'  MTTR          : {mttr}')
    print(f'  30-Day Repeats: {find_repeat_failures(wos, recs)}')
    if prompt('Export MTTR JSON? (yes/no)', 'no').lower() in {'y', 'yes'}:
        print(f'  [OK] Saved to {save_report_json(mttr, ROOT / "mttr_report.json")}')


@safe_action
def action_summary(state):
    print(f'  Assets={len(state["assets"])}, Techs={len(state["technicians"])}, WOs={len(state["work_orders"])}')
    for wo in state['work_orders'].values():
        print(f'    {wo.wo_id[:8]} | {wo.asset_id} | {wo.priority} | {wo.status} | tech={wo.technician_id}')


def main():
    state = {
        'assets': {a.asset_id: a for a in seed_assets()},
        'technicians': seed_technicians(),
        'work_orders': {},
        'open_work_orders': {},
        'repair_records': [],
        'part_issues': [],
        'parts': {
            'BRG-204': SparePart('BRG-204', 10, 45.00),
            'BLT-110': SparePart('BLT-110', 8, 28.50),
            'SNS-009': SparePart('SNS-009', 12, 19.25),
            'FLT-301': SparePart('FLT-301', 6, 35.00),
        },
    }
    actions = {
        '1': action_log_breakdown, '2': action_dispatch, '3': action_start_work, '4': action_parts,
        '5': action_complete_and_close, '6': action_update_priority, '7': action_reports_and_sla, '8': action_summary,
    }
    menu = (
        '\n--- MENU ---\n'
        '  1. Log Breakdown\n'
        '  2. Assign Technician\n'
        '  3. Start (LOTO)\n'
        '  4. Parts\n'
        '  5. Complete / Close\n'
        '  6. Priority\n'
        '  7. Reports / SLA\n'
        '  8. Summary\n'
        '  0. Exit'
    )
    while True:
        print(menu)
        choice = input('Choose option: ').strip()
        if choice == '0':
            return 0
        if handler := actions.get(choice):
            handler(state)
        else:
            print('  Invalid choice (0-8).')


if __name__ == '__main__':
    sys.exit(main())
