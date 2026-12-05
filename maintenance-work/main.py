"""Interactive Menu CLI for MFG-CP-06 (Breakdown & Corrective Work Order Management).

Run from inside maintenance-work/:
    python main.py
"""

from datetime import datetime, timedelta, timezone
from functools import wraps
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from errors import MaintenanceError
from intake.priority import update_priority
from intake.request import create_breakdown_request
from models import Asset, RepairRecord, SparePart
from reports.mttr import calculate_mttr, save_report_json
from reports.repeats import find_repeat_failures
from scripts.seed import seed_assets, seed_technicians
from sla.monitor import check_p1_sla
from workorders.dispatch import assign_technician
from workorders.lockout import requires_lockout, start_work
from workorders.parts import issue_part, receive_parts, request_parts
from workorders.repair import close_work_order, complete_work_order


def safe_action(func):
    """Decorator that catches domain/input errors so the menu never crashes."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except MaintenanceError as err:
            print(f"  [BLOCKED] {err}")
        except ValueError as err:
            print(f"  [INPUT ERROR] {err}")
        return None

    return wrapper


def prompt_text(label, default=None):
    """Read trimmed text input with an optional default value."""
    suffix = f" [{default}]" if default is not None else ""
    entered = input(f"  {label}{suffix}: ").strip()
    if entered:
        return entered
    return default if default is not None else ""


def prompt_int(label):
    """Read a whole integer cleanly (raises ValueError with clear message if invalid)."""
    raw = input(f"  {label}: ").strip()
    return int(raw)


def create_initial_parts():
    """Create initial warehouse spare parts stock."""
    return {
        "BRG-204": SparePart("BRG-204", stock_qty=10, unit_cost=45.00),
        "BLT-110": SparePart("BLT-110", stock_qty=8, unit_cost=28.50),
        "SNS-009": SparePart("SNS-009", stock_qty=12, unit_cost=19.25),
        "FLT-301": SparePart("FLT-301", stock_qty=6, unit_cost=35.00),
    }


def pick_work_order(state, allowed_statuses=None):
    """Select an existing work order by ID or index."""
    wos = list(state["work_orders"].values())
    if allowed_statuses is not None:
        wos = [wo for wo in wos if wo.status in allowed_statuses]
    if not wos:
        print("  No matching work orders available.")
        return None

    print("\n  Available Work Orders:")
    for idx, wo in enumerate(wos, 1):
        print(
            f"    {idx}. {wo.wo_id[:8]} | asset={wo.asset_id} | status={wo.status} "
            f"| prio={wo.priority} | tech={wo.technician_id}"
        )

    choice = prompt_text("Select number or Work Order ID prefix")
    if choice.isdigit():
        pos = int(choice) - 1
        if 0 <= pos < len(wos):
            return wos[pos]
    for wo in wos:
        if wo.wo_id.startswith(choice):
            return wo
    print("  Work order not found.")
    return None


def _resolve_or_register_asset(assets, asset_id):
    """Return an existing registered asset or prompt for a new asset definition."""
    if asset_id in assets:
        existing = assets[asset_id]
        print(f"  Using registered {existing} | causes={existing.cause_codes}")
        return existing

    zone = prompt_text("Zone (Zone-A/Zone-B/Zone-C)", default="Zone-A")
    crit = prompt_text("Criticality (A/B/C)", default="B").upper()
    energy_raw = prompt_text(
        "Energy types comma-separated (electrical,mechanical,hydraulic)",
        default="mechanical",
    )
    energies = [item.strip().lower() for item in energy_raw.split(",") if item.strip()]
    causes_raw = prompt_text(
        "Allowed cause codes comma-separated", default="OVERHEAT,BEARING_WEAR"
    )
    causes = [code.strip().upper() for code in causes_raw.split(",") if code.strip()]
    created_asset = Asset(asset_id, zone, crit, energies, causes)
    assets[asset_id] = created_asset
    return created_asset


@safe_action
def action_log_breakdown(state):
    """1. Log a breakdown request (F-01, F-02)."""
    assets = state["assets"]
    sample_ids = ", ".join(sorted(assets.keys())[:6])
    print(f"\n  Sample Asset IDs: {sample_ids} ... (or enter a new ID)")
    asset_id = prompt_text("Asset ID", default="AST-001").upper()
    asset = _resolve_or_register_asset(assets, asset_id)

    reporter = prompt_text("Reported by")
    symptom = prompt_text("Symptom (<= 500 chars)")
    safety = prompt_text("Safety impact (none/minor/major)", default="none").lower()
    production = prompt_text(
        "Production impact (none/partial/line_down)", default="none"
    ).lower()
    skill = prompt_text(
        "Skill required (electrical/mechanical/hydraulic/instrumentation)",
        default="mechanical",
    ).lower()

    req, wo = create_breakdown_request(
        asset=asset,
        reported_by=reporter,
        symptom=symptom,
        safety_impact=safety,
        production_impact=production,
        skill_required=skill,
        created_at=datetime.now(timezone.utc),
    )
    state["requests"][req.request_id] = req
    state["work_orders"][wo.wo_id] = wo

    print(f"  [OK] Logged {req} -> {wo}")
    print(
        f"       Due by: {wo.due_by.strftime('%Y-%m-%d %H:%M UTC')} "
        f"| Supervisor notified: {wo.supervisor_notified}"
    )


@safe_action
def action_dispatch(state):
    """2. Assign an eligible technician (F-04, R-03)."""
    wo = pick_work_order(state, allowed_statuses={"new"})
    if wo is None:
        return
    shift = prompt_text("Current shift (A/B/C)", default="A").upper()
    if shift not in {"A", "B", "C"}:
        raise ValueError("shift must be A, B, or C")

    asset = state["assets"][wo.asset_id]
    tech = assign_technician(
        wo, asset, state["technicians"], state["open_work_orders"], shift
    )
    print(
        f"  [OK] Assigned {tech} | status={wo.status} "
        f"| open_jobs={state['open_work_orders'][tech.tech_id]}"
    )


@safe_action
def action_start_work(state):
    """3. Confirm LOTO and start work (F-05, R-04)."""
    wo = pick_work_order(state, allowed_statuses={"assigned"})
    if wo is None:
        return
    asset = state["assets"][wo.asset_id]
    if requires_lockout(asset):
        print(f"  Asset requires LOTO isolation: {asset.energy_types}")
        confirmed_text = prompt_text("Lock-out confirmed? (yes/no)", default="yes").lower()
        confirmed = confirmed_text in {"y", "yes", "true"}
        lock_no = prompt_text("Lock number")
    else:
        confirmed = False
        lock_no = None

    start_work(
        wo,
        asset,
        lock_out_confirmed=confirmed,
        lock_number=lock_no,
        now=datetime.now(timezone.utc),
    )
    print(f"  [OK] Work started: status={wo.status}, lock_number={wo.lock_number}")


@safe_action
def action_parts(state):
    """4. Pause for parts, issue spare parts, or resume work (F-03, F-06)."""
    wo = pick_work_order(state, allowed_statuses={"in_progress", "waiting_parts"})
    if wo is None:
        return

    print("  1. Pause work order (waiting_parts)")
    print("  2. Issue spare part from stock")
    print("  3. Resume work order (in_progress)")
    sub = prompt_text("Choose action (1/2/3)", default="2")

    if sub == "1":
        request_parts(wo)
        print(f"  [OK] Status updated to {wo.status}")
    elif sub == "2":
        print("  Warehouse Stock:")
        for pno, sp in state["parts"].items():
            print(f"    {pno}: qty={sp.stock_qty}, unit_cost=${sp.unit_cost:.2f}")
        part_no = prompt_text("Part number", default="BRG-204").upper()
        if part_no not in state["parts"]:
            raise ValueError(f"unknown spare part: {part_no}")
        qty = prompt_int("Quantity to issue")
        issue_id = len(state["part_issues"]) + 1
        issue = issue_part(issue_id, wo, state["parts"][part_no], qty)
        state["part_issues"].append(issue)
        print(
            f"  [OK] Issued {issue.part_no} x{issue.qty} "
            f"| remaining={state['parts'][part_no].stock_qty} | wo.parts_cost=${wo.parts_cost:.2f}"
        )
    elif sub == "3":
        receive_parts(wo)
        print(f"  [OK] Status resumed to {wo.status}")
    else:
        print("  Unknown parts option.")


@safe_action
def action_complete_and_close(state):
    """5. Complete and close a work order with repair record (F-06, R-05, R-06)."""
    wo = pick_work_order(state, allowed_statuses={"in_progress", "completed"})
    if wo is None:
        return
    asset = state["assets"][wo.asset_id]

    if wo.status == "in_progress":
        action = prompt_text("Action taken")
        complete_work_order(wo, action, now=datetime.now(timezone.utc))
        print("  [OK] Marked completed. Now enter Repair Record to close:")

    print(f"  Valid cause codes for {asset.asset_id}: {asset.cause_codes}")
    cause_code = prompt_text("Cause code").upper()
    downtime_min = prompt_int("Downtime in whole minutes (>= 0)")
    root_cause = prompt_text(
        f"Root cause text (required for P1/P2; current={wo.priority})"
    )
    closed_by = prompt_text("Closed by (Tech ID)", default=wo.technician_id or "TECH-01")

    record = RepairRecord(
        wo_id=wo.wo_id,
        cause_code=cause_code,
        action_taken=wo.action_taken or "Repair completed",
        downtime_min=downtime_min,
        closed_by=closed_by,
        root_cause_text=root_cause or None,
    )
    close_work_order(wo, asset, record, now=datetime.now(timezone.utc))
    state["repair_records"].append(record)
    if wo.technician_id and state["open_work_orders"].get(wo.technician_id, 0) > 0:
        state["open_work_orders"][wo.technician_id] -= 1
    print(f"  [OK] Closed {wo.wo_id[:8]} | {record}")


@safe_action
def action_update_priority(state):
    """6. Update work order priority (blocked once closed per R-01)."""
    wo = pick_work_order(state)
    if wo is None:
        return
    new_prio = prompt_text("New priority (P1/P2/P3/P4)").upper()
    update_priority(wo, new_prio)
    print(f"  [OK] Priority updated to {wo.priority} | new due_by={wo.due_by}")


@safe_action
def action_reports_and_sla(state):
    """7. View MTTR, 30-day repeat failures, P1 SLA alerts & optional JSON export (F-07, F-08)."""
    wos = list(state["work_orders"].values())
    recs = state["repair_records"]
    assets = list(state["assets"].values())

    print("\n  --- SLA & RELIABILITY REPORTS ---")
    p1_alerts = check_p1_sla(wos, now=datetime.now(timezone.utc))
    print(f"  P1 SLA Alerts : {len(p1_alerts)} -> {p1_alerts}")

    mttr_all = calculate_mttr(wos, recs, assets=assets)
    print(f"  Overall MTTR  : {mttr_all}")

    repeats = find_repeat_failures(wos, recs)
    print(f"  30-Day Repeats: {repeats}")

    save_opt = prompt_text("Export MTTR report to JSON? (yes/no)", default="no").lower()
    if save_opt in {"y", "yes"}:
        out_path = save_report_json(mttr_all, ROOT / "mttr_report.json")
        print(f"  [OK] Saved report to {out_path}")


@safe_action
def action_view_summary(state):
    """8. View seeded assets, technicians, work orders, and spare parts."""
    print(f"\n  Seeded Assets      : {len(state['assets'])} (Zones: Zone-A, Zone-B, Zone-C)")
    print(f"  Seeded Technicians : {len(state['technicians'])} (Shifts: A, B, C)")
    print(f"  Work Orders        : {len(state['work_orders'])}")
    for wo in state["work_orders"].values():
        print(
            f"    - {wo.wo_id[:8]} | {wo.asset_id} | {wo.priority} | {wo.status} "
            f"| tech={wo.technician_id} | parts=${wo.parts_cost:.2f}"
        )
    print("  Spare Parts Stock:")
    for sp in state["parts"].values():
        print(f"    - {sp}")


def build_state():
    """Initialize application state with TDD Section 20 seed data."""
    assets = {a.asset_id: a for a in seed_assets()}
    technicians = seed_technicians()
    return {
        "assets": assets,
        "technicians": technicians,
        "requests": {},
        "work_orders": {},
        "open_work_orders": {},
        "repair_records": [],
        "parts": create_initial_parts(),
        "part_issues": [],
    }


def _print_menu_header(state):
    print("\n======================================================")
    print("  MFG-CP-06 · BREAKDOWN & CORRECTIVE WORK MANAGEMENT")
    print("======================================================")
    print(
        f"  Loaded {len(state['assets'])} assets, {len(state['technicians'])} technicians, "
        f"{len(state['parts'])} spare parts."
    )
    print("\n--- MENU ---")
    print("  1. Log Breakdown Request (F-01, F-02)")
    print("  2. Assign Technician (F-04, R-03)")
    print("  3. Start Work with LOTO Check (F-05, R-04)")
    print("  4. Manage / Issue Spare Parts (F-03, F-06)")
    print("  5. Complete & Close Work Order (F-06, R-05, R-06)")
    print("  6. Update Priority (R-01 Lock Check)")
    print("  7. SLA Monitor, MTTR & Repeat Report (F-07, F-08)")
    print("  8. View Summary & Inventory")
    print("  0. Exit")


def main():
    """Run the interactive maintenance work order management menu."""
    state = build_state()
    actions = {
        "1": action_log_breakdown,
        "2": action_dispatch,
        "3": action_start_work,
        "4": action_parts,
        "5": action_complete_and_close,
        "6": action_update_priority,
        "7": action_reports_and_sla,
        "8": action_view_summary,
    }

    while True:
        _print_menu_header(state)
        choice = input("Choose option: ").strip()
        if choice == "0":
            print("Exiting MFG-CP-06.")
            return 0
        handler = actions.get(choice)
        if handler is None:
            print("  Invalid choice. Please enter 0-8.")
            continue
        handler(state)


if __name__ == "__main__":
    sys.exit(main())