from datetime import datetime, timedelta, timezone
from functools import wraps
import logging
import os
from pathlib import Path
import sys
import time

# Ensure maintenance-work/ is on sys.path whether run directly or via -m
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from errors import MaintenanceError
from intake.priority import update_priority
from intake.request import create_breakdown_request
from models import RepairRecord, SparePart, WorkOrder
from reports.mttr import calculate_mttr
from reports.repeats import find_repeat_failures
from scripts.seed import generate_breakdowns, seed_assets, seed_technicians
from sla.monitor import check_p1_sla
from workorders.dispatch import assign_technician
from workorders.lockout import start_work
from workorders.parts import issue_part, receive_parts, request_parts
from workorders.repair import close_work_order, complete_work_order

RESET, BOLD, DIM = "\033[0m", "\033[1m", "\033[2m"
GREEN, YELLOW, CYAN, RED, MAGENTA = "\033[32m", "\033[33m", "\033[36m", "\033[31m", "\033[35m"
COLORS = {logging.INFO: GREEN, logging.WARNING: YELLOW, logging.ERROR: RED}

log = logging.getLogger("mfg_cp_06.cli")


def _format_record(record):
    if getattr(record, "raw", False):
        return record.getMessage()
    level_color = COLORS.get(record.levelno, "")
    return f"  {BOLD}{level_color}{record.levelname:<5}{RESET} {record.getMessage()}"


def _configure_cli_logger():
    if os.name == "nt":
        os.system("")
    root_log = logging.getLogger("mfg_cp_06")
    root_log.setLevel(logging.INFO)
    root_log.propagate = False
    if not root_log.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.format = _format_record
        root_log.addHandler(handler)


def cli_app(title):
    """Decorator that configures colorized logging, banners, and error handling."""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            _configure_cli_logger()
            log.info(
                "\n%s%s==================== %s ====================%s",
                BOLD,
                CYAN,
                title,
                RESET,
                extra={"raw": True},
            )
            try:
                ok = func(*args, **kwargs)
            except MaintenanceError as err:
                log.error("%sFAILED:%s %s", RED + BOLD, RESET, err)
                return 1

            if ok == 0:
                log.info(
                    "%s%s================== ALL 8 FEATURES (F-01..F-08) VERIFIED ==================%s\n",
                    BOLD,
                    GREEN,
                    RESET,
                    extra={"raw": True},
                )
            return ok

        return wrapper

    return decorator


def section(title):
    """Decorator that logs a colorized section header and elapsed time."""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            log.info("%s%s--- %s ---%s", BOLD, CYAN, title, RESET)
            started_at = time.perf_counter()
            result = func(*args, **kwargs)
            elapsed_ms = (time.perf_counter() - started_at) * 1000
            log.info("%sdone in %.2f ms%s", DIM, elapsed_ms, RESET)
            return result

        return wrapper

    return decorator


def blocked_check(rule_id, description):
    """Decorator that verifies a rule blocks invalid input and logs green PASS."""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                func(*args, **kwargs)
            except MaintenanceError as err:
                log.info(
                    "%s[%-4s]%s %-44s %sBLOCKED (%s)%s",
                    MAGENTA + BOLD,
                    rule_id,
                    RESET,
                    description,
                    GREEN + BOLD,
                    type(err).__name__,
                    RESET,
                )
                return True

            log.error(
                "[%-4s] %-44s %sUNBLOCKED%s",
                rule_id,
                description,
                RED + BOLD,
                RESET,
            )
            return False

        return wrapper

    return decorator


def log_row(tag, label, detail, status="OK"):
    log.info(
        "%s[%-4s]%s %-24s %-38s %s%s%s",
        CYAN + BOLD,
        tag,
        RESET,
        label,
        detail,
        GREEN + BOLD,
        status,
        RESET,
    )


@section("STEP 1 · MASTER & SEED DATA")
def step_seed():
    assets = seed_assets()
    technicians = seed_technicians()
    sample = list(generate_breakdowns(assets, count=5))
    log_row("SEED", "Plant Master Data", f"{len(assets)} assets, {len(technicians)} technicians")
    log_row("GEN", "Breakdown Generator", f"yielded {len(sample)} sample history items")
    return assets, technicians


@section("STEP 2 · INTAKE, PRIORITY & SLA MONITORING")
def step_intake_and_sla(asset, technicians, now):
    req, wo = create_breakdown_request(
        asset,
        "operator_1",
        "Main motor overheating on press line",
        "major",
        "none",
        skill_required=technicians[0].skills[0],
        created_at=now,
    )
    log_row("F-01", "Breakdown Logged", f"asset={req.asset_id}, by={req.reported_by}")
    log_row(
        "F-02",
        "Priority & SLA Due",
        f"priority={wo.priority}, due={wo.due_by.strftime('%H:%M UTC')}",
    )
    a1 = check_p1_sla([wo], now=now + timedelta(minutes=35))
    a2 = check_p1_sla([wo], now=now + timedelta(hours=2, minutes=5))
    log_row(
        "F-08",
        "P1 SLA Monitor",
        f"35m={a1[0]['level']}, 2h={a2[0]['level']}",
        status="NOTIFIED",
    )
    return wo


@section("STEP 3 · DISPATCH, LOTO SAFETY & SPARE PARTS")
def step_execute_work(wo, asset, technicians, now):
    tech = assign_technician(wo, asset, technicians, {}, technicians[0].shift)
    log_row("F-04", "Technician Assigned", f"{tech.tech_id} (zone={tech.zone}, shift={tech.shift})")

    start_work(
        wo,
        asset,
        lock_out_confirmed=True,
        lock_number="LOTO-101",
        now=now + timedelta(minutes=40),
    )
    log_row("F-05", "LOTO Verified", f"lock={wo.lock_number}, status={wo.status}")

    request_parts(wo)
    log_row("F-03", "Paused for Parts", f"status={wo.status}")

    part = SparePart(part_no="BRG-204", stock_qty=10, unit_cost=45.0)
    issue_part(1, wo, part, qty=2)
    receive_parts(wo)
    log_row(
        "F-06",
        "Parts Issued & Resumed",
        f"BRG-204 x2, stock={part.stock_qty}, cost=${wo.parts_cost:.2f}",
    )
    return tech, part


@section("STEP 4 · COMPLETION, CLOSURE & RELIABILITY REPORTS")
def step_close_and_report(wo, asset, tech, now):
    complete_work_order(
        wo, "Replaced worn bearing and cooled motor", now=now + timedelta(minutes=90)
    )
    r1 = RepairRecord(
        wo.wo_id,
        asset.cause_codes[0],
        "Replaced worn bearing",
        50,
        tech.tech_id,
        "Lack of lubrication",
    )
    close_work_order(wo, asset, r1, now=now + timedelta(minutes=95))
    log_row("F-06", "Work Order Closed", f"status={wo.status}, downtime={r1.downtime_min}m")

    later = now + timedelta(days=15)
    _, wo2 = create_breakdown_request(
        asset, "operator_2", "Bearing noise again", "minor", "partial", created_at=later
    )
    wo2.status = "completed"
    r2 = RepairRecord(
        wo2.wo_id,
        asset.cause_codes[0],
        "Realigned shaft",
        70,
        tech.tech_id,
        "Misaligned coupling",
    )
    close_work_order(wo2, asset, r2, now=later + timedelta(minutes=70))

    mttr = calculate_mttr([wo, wo2], [r1, r2])
    repeats = find_repeat_failures([wo, wo2], [r1, r2])
    log_row(
        "F-07",
        "MTTR Calculated",
        f"avg={mttr['mttr_min']} min across {mttr['count']} closed jobs",
    )
    log_row(
        "R-07",
        "Repeat Failure Found",
        f"{repeats[0]['asset_id']} ({repeats[0]['cause_code']}) x2 in 15d",
        status="FLAGGED",
    )


@section("STEP 5 · BUSINESS RULE GUARDRAILS (NEGATIVE CHECKS)")
def step_guardrails(closed_wo, asset, part, now):
    checks = [
        blocked_check("R-01", "Change priority on closed work order")(
            lambda: update_priority(closed_wo, "P4")
        ),
        blocked_check("R-04", "Start energy asset without LOTO lock")(
            lambda: start_work(
                WorkOrder("W", "R", asset.asset_id, status="assigned"), asset, False, None, now
            )
        ),
        blocked_check("R-05", "Close work order without repair record")(
            lambda: close_work_order(
                WorkOrder("W", "R", asset.asset_id, status="completed"), asset, None, now
            )
        ),
        blocked_check("F-06", "Issue spare parts exceeding stock")(
            lambda: issue_part(
                99, WorkOrder("W", "R", asset.asset_id, status="in_progress"), part, 999
            )
        ),
    ]
    return all(check() for check in checks)


@cli_app("MFG-CP-06 · SPRINT 1 LIVE DEMO")
def run_demo():
    """Run an end-to-end Sprint 1 walkthrough for MFG-CP-06."""
    now = datetime(2026, 12, 3, 9, 0, tzinfo=timezone.utc)
    assets, technicians = step_seed()
    wo = step_intake_and_sla(assets[0], technicians, now)
    tech, part = step_execute_work(wo, assets[0], technicians, now)
    step_close_and_report(wo, assets[0], tech, now)
    return 0 if step_guardrails(wo, assets[0], part, now) else 1



if __name__ == "__main__":
    sys.exit(run_demo())