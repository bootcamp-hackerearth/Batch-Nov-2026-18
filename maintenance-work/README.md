# MFG-CP-06 — Breakdown & Corrective Work Order Management (Sprint 1)

## Problem Statement
Breakdown requests on the shop floor are currently phoned in and recorded on paper, causing inconsistent response times, incomplete repair history, and missed repeat failures. This Python CLI system logs breakdown requests electronically, assigns priority (`P1`–`P4`), dispatches qualified technicians, enforces Lock-Out Tag-Out (LOTO) safety, tracks spare parts, and calculates MTTR and 30-day repeat failures.

## Folder Structure (TDD Section 20)
```
maintenance-work/
  config.py          # Response targets & repeat window defaults
  errors.py          # Custom exceptions for R-01 to R-07
  models.py          # Domain classes for all 6 tables + SparePart
  cli.py             # Thin CLI demo runner
  intake/
    request.py       # F-01 breakdown request intake & validation
    priority.py      # F-02, R-01, R-02 priority matrix & due_by
  workorders/
    lifecycle.py     # F-03 work order state machine
    dispatch.py      # F-04, R-03 technician dispatch + @log_step decorator
    lockout.py       # F-05, R-04 LOTO verification before start
    parts.py         # F-06 spare part issue & stock reduction
    repair.py        # F-06, R-05, R-06 complete & close with repair record
  reports/
    mttr.py          # F-07 MTTR calculation & JSON export (`with`)
    repeats.py       # F-07, R-07 30-day repeat failure detection
  sla/
    monitor.py       # F-08 P1 SLA breach check & requests alert
  scripts/
    seed.py          # 40 assets, 12 technicians, 300 breakdown generator
  tests/
    test_maintenance.py  # Automated tests T-01 to T-08
```

## Setup & Run
```powershell
python -m pytest -v maintenance-work/tests/test_maintenance.py
mypy maintenance-work/
python -m maintenance-work.cli
```

## Design Decisions
- **Priority matrix:** Uses `safety_impact`, `production_impact`, and `asset.criticality` (`A`/`B`/`C`) so safety-critical and line-down failures always get `P1` (30 min).
- **Dispatch rule:** Requires matching skill and active shift (`P1` falls back to `on_call`), then prefers same zone and fewest open work orders to keep travel short and load balanced.
- **Repeat failure window:** 30 days on the same `(asset_id, cause_code)` pair catches chronic machine faults quickly.
