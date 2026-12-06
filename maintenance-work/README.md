# MFG-CP-06 - Breakdown & Corrective Work Order Management System

## 1. Project Details

- **Domain:** Manufacturing - Maintenance & Asset Management
- **Process Area:** Plant Reliability & Asset Care
- **Capstone Project ID:** MFG-CP-06
- **Programme:** G.A. Menon Academy - Engineering Programme
- **Version:** 1.0 - Sprint 1
- **Date:** 06 Dec 2026

The project source code is contained in the `maintenance-work` directory.

## 2. Problem Statement

Breakdown requests are reported to the maintenance desk through phone calls and recorded on paper. Because of this, response times vary and repair history is incomplete. Repeat breakdowns on the same machine are difficult to identify.

Slow repairs increase machine downtime, and missing repair history makes it difficult to identify recurring reliability problems.

## 3. Project Objectives

- Log every breakdown request electronically with priority and response targets.
- Record repair history against each asset for reliability analysis.
- Improve breakdown management through technician dispatch and work order tracking.
- Identify recurring failures and calculate Mean Time to Repair (MTTR).
- Provide an interactive CLI and a repeatable seeded lifecycle demonstration.

## 4. Project Scope

- Breakdown request logging and prioritisation
- Technician dispatch by skill, shift, zone and workload
- Work order lifecycle management
- Lock-out Tag-out (LOTO) validation
- Repair recording and asset history
- Spare parts issue and stock management
- SLA monitoring
- MTTR calculation and filtering
- Repeat failure reporting
- JSON sample data and seed top-up
- Interactive CLI menu and seeded full-lifecycle demo

## 5. Technologies and Concepts

- Python 3
- Object-Oriented Programming (OOP)
- Python dataclasses
- Functions and modules
- Exception handling and validation
- Type hints
- JSON file handling
- Environment configuration through `os.getenv`
- Pytest, pytest-cov and mypy
- Git and GitHub
- Command-Line Interface (CLI)
- Logging and timing decorators

The runtime application uses the Python standard library only. The packages in `requirements.txt` are development and testing tools.

## 6. Project Structure

```text
maintenance-work/
├── intake/
│   ├── __init__.py
│   ├── request.py       # Breakdown request intake
│   └── priority.py      # Priority matrix and response targets
├── workorders/
│   ├── __init__.py
│   ├── lifecycle.py     # Work order state transitions
│   ├── dispatch.py      # Technician dispatch
│   ├── lockout.py       # Lock-out/tag-out validation
│   ├── repair.py        # Repair record and work order closure
│   └── parts.py         # Spare parts stock consumption
├── reports/
│   ├── __init__.py
│   ├── mttr.py          # Mean Time to Repair
│   └── repeats.py       # Repeat failure detection
├── sla/
│   ├── __init__.py
│   └── monitor.py       # SLA response monitoring
├── services/
│   ├── __init__.py
│   ├── intake.py        # IntakeService
│   ├── work_orders.py   # WorkOrderService
│   ├── reporting.py     # ReportService
│   └── sla.py           # SlaService
├── scripts/
│   ├── __init__.py
│   └── seed.py          # Sample data top-up
├── tests/
│   ├── test_cli.py
│   ├── test_config.py
│   ├── test_decorators.py
│   ├── test_dispatch.py
│   ├── test_exceptions.py
│   ├── test_intake_service.py
│   ├── test_lifecycle.py
│   ├── test_lockout.py
│   ├── test_models.py
│   ├── test_mttr.py
│   ├── test_parts.py
│   ├── test_priority.py
│   ├── test_repair.py
│   ├── test_repeats.py
│   ├── test_report_service.py
│   ├── test_request.py
│   ├── test_seed.py
│   ├── test_sla.py
│   ├── test_sla_service.py
│   ├── test_storage.py
│   └── test_work_order_service.py
├── .gitignore
├── README.md
├── cli.py               # Interactive menu and seeded demo
├── config.py            # Response targets and repeat window
├── decorators.py        # @logged and @timed
├── exceptions.py        # Business-rule exception hierarchy
├── maintenance_data.json
├── models.py            # Dataclass table models
├── requirements.txt
└── storage.py           # JSON load and save
```

### Layer Responsibilities

| Layer | Files | Responsibility |
|---|---|---|
| Models | `models.py` | Dataclass table models and field validation |
| Errors | `exceptions.py` | `MaintenanceError` exception hierarchy |
| Config | `config.py` | Response targets and repeat window |
| Persistence | `storage.py` | JSON load and save |
| Domain | `intake/`, `workorders/`, `reports/`, `sla/` | Business rules |
| Services | `services/` | Service wrappers used by the CLI |
| CLI | `cli.py` | Interactive menu and seeded lifecycle demo |
| Seed | `scripts/seed.py` | Sample data top-up |
| Tests | `tests/` | Pytest suite |

### Table Models

All six table classes are dataclasses in `models.py`. Field validation runs in `__post_init__` where required.

| Table | Class | Notes |
|---|---|---|
| Asset | `Asset` | Criticality, energy types, cause codes |
| Breakdown request | `BreakdownRequest` | Priority and creation time |
| Work order | `WorkOrder` | Lifecycle status, timestamps, parts cost |
| Technician | `Technician` | Skills, zone, shift, on-call, absent |
| Repair record | `RepairRecord` | Cause, action, downtime, root cause |
| Part issue | `PartIssue` | Quantity, unit cost, total cost |

### Feature-to-Module Map

| ID | Feature | Module | Domain service | Tests |
|---|---|---|---|---|
| F-01 | Breakdown request | `intake/request.py` | `IntakeService.create_request` | `test_request.py` |
| F-02 | Priority matrix | `intake/priority.py` | `IntakeService.calculate_priority`, `calculate_due_by`, `change_priority` | `test_priority.py` |
| F-03 | Work order lifecycle | `workorders/lifecycle.py` | `WorkOrderService.assign`, `start`, `request_parts`, `resume`, `complete`, `close` | `test_lifecycle.py` |
| F-04 | Dispatch | `workorders/dispatch.py` | `WorkOrderService.dispatch` | `test_dispatch.py` |
| F-05 | Lock-out tag-out | `workorders/lockout.py` | `WorkOrderService.confirm_lockout`, `validate_lockout` | `test_lockout.py` |
| F-06 | Repair and parts | `workorders/repair.py`, `workorders/parts.py` | `WorkOrderService.close_work_order`, `consume_parts` | `test_repair.py`, `test_parts.py` |
| F-07 | Metrics | `reports/mttr.py`, `reports/repeats.py` | `ReportService.mttr`, `repeat_failures` | `test_mttr.py`, `test_repeats.py` |
| F-08 | SLA monitoring | `sla/monitor.py` | `SlaService.monitor` | `test_sla.py` |
| F-09 | CLI and demo | `cli.py` | `MaintenanceCLI` | `test_cli.py` |
| F-10 | JSON storage and seed | `storage.py`, `scripts/seed.py` | `load_data`, `save_data`, `seed_json` | `test_storage.py`, `test_seed.py` |

## 7. Main Features

### 7.1 Breakdown Request Management

- Create and view breakdown requests.
- Validate request details.
- Calculate priority from safety impact, production impact and asset criticality.
- Calculate response deadlines from the selected priority.
- Create a matching work order in `new` status with a sequential ID.

### 7.2 Priority Matrix

| Condition | Priority |
|---|---|
| Safety impact is `major` OR production impact is `line_down` | P1 |
| Safety impact is `minor` OR production impact is `partial` | P2 |
| No safety or production impact, asset criticality `A` | P2 |
| No safety or production impact, asset criticality `B` or `C` | P3 |
| All other combinations | P4 |

Response targets:

| Priority | Response Target |
|---|---|
| P1 | 30 minutes |
| P2 | 2 hours |
| P3 | 8 hours |
| P4 | 3 working days |

P4 targets skip weekends. Public holidays are not modelled.

The response targets and repeat window are configurable through environment variables.

### 7.3 Technician Dispatch

- Match technicians by required skill, shift and zone.
- Exclude technicians marked absent.
- Select the candidate with the fewest open work orders.
- Use the lowest technician ID when open work order counts are equal.
- For P1 breakdowns, consider on-call technicians when no normal on-shift candidate is available.
- Require the selected technician to be in the asset's zone.
- Raise `NoTechnicianError` when no suitable same-zone technician exists.

**Dispatch design decision:** This project does not fall back to technicians in other zones. A work order remains unassigned until a qualified, available technician in the asset's zone can take it.

### 7.4 Work Order Management

Work order states:

- `new`
- `assigned`
- `in_progress`
- `waiting_parts`
- `completed`
- `closed`

| From | Action | To |
|---|---|---|
| `new` | Assign technician | `assigned` |
| `assigned` | Start work, after lock-out validation | `in_progress` |
| `in_progress` | Request parts | `waiting_parts` |
| `waiting_parts` | Resume work | `in_progress` |
| `in_progress` | Complete work | `completed` |
| `completed` | Close with a matching repair record | `closed` |

The application sets `started_at`, `completed_at` and `closed_at` automatically when the corresponding transition succeeds. Parts costs are accumulated on the work order.

### 7.5 Lock-out Tag-out (LOTO)

- Require lock-out confirmation for assets with `electrical`, `mechanical` or `hydraulic` energy types.
- Require a lock number before work can start.
- Prevent work from starting without the required lock-out confirmation.
- Accept lock-out confirmation only while the work order is `new` or `assigned`.
- Reject lock-out changes once work has started or the work order is completed or closed.
- Allow assets with no energy types to start without a lock-out.

### 7.6 Repair Recording

- Record cause code, action taken, downtime and optional root cause text.
- Validate the cause code against the asset's cause code list.
- Require an action description.
- Require downtime to be a whole number greater than or equal to zero.
- Require root cause details for P1 and P2 breakdowns.
- Require a matching repair record before a work order can be closed.
- Store repair records as historical records. The CLI does not modify them after creation.

### 7.7 Spare Parts Management

- Maintain spare stock quantities.
- Add new spare parts and increase existing stock.
- Issue parts against eligible work orders.
- Validate available stock before issuing parts.
- Aggregate duplicate part entries by part number before validating stock.
- Reject the whole issue when the combined requested quantity exceeds available stock.
- Leave stock unchanged when validation fails.
- Reduce stock after a successful issue.
- Calculate individual part cost and total parts cost for a work order.

The interactive CLI's **Request Parts** action consumes stock immediately, records a `PartIssue`, and updates the work order's parts cost. Parts are not consumed a second time when the work order is closed.

### 7.8 Reports and Monitoring

**MTTR Report**

MTTR is calculated using:

```text
MTTR = Total Downtime Minutes / Number of Closed Work Orders
```

The report includes closed work orders whose `closed_at` timestamp falls inside the selected period and whose asset is in scope. Downtime values come from matching repair records. A closed work order without a repair record contributes zero downtime.

The report supports:

- All assets
- Asset class filtering
- From-date filtering
- To-date filtering
- Combined asset class and date filtering

For this Sprint 1 implementation, **asset class is represented by asset criticality (A, B or C)**. Date filters include both the selected start date and end date.

**Repeat Failure Report**

A repeat failure is reported when:

- The asset is the same.
- The cause code is the same.
- Two closed work orders have closure times within the configured 30-day window.

**SLA Monitoring**

- Monitor P1 and P2 response targets.
- Generate in-application supervisor notification messages when a target is missed.
- P1 produces a level 1 notification after the P1 target. If it is still not started at the P2 target, the notification escalates to level 2.
- P2 produces a level 1 notification after the P2 target.
- Ignore work orders that have already started or are no longer in `new` or `assigned` status.

### 7.9 CLI and Demo

The CLI provides these menu options:

1. Create Breakdown Request
2. View Breakdown Requests
3. View Work Orders
4. Register Technician
5. Assign Technician
6. Confirm Lock-out
7. Start Work Order
8. Request Parts
9. Resume Work Order
10. Complete Work Order
11. Close Work Order
12. View MTTR Report
13. View Repeat Failure Report
14. Check SLA
15. Add Spare Stock
16. View Spare Stock
17. Run Full Lifecycle Demo
0. Exit

**Interactive menu behavior**

- Options `1` to `16` start with empty in-memory data on every run.
- They only show data created during the current session.
- They do not read or overwrite `maintenance_data.json`.
- Exiting discards the interactive session data.
- Option `17` loads `maintenance_data.json` and runs the seeded lifecycle demo read-only.
- The demo does not save changes.

### 7.10 Business Rules

| Rule | Enforcement | Exception |
|---|---|---|
| R-01 | Priority cannot change after work order closure | `PriorityChangeNotAllowed` |
| R-02 | A valid priority is required to calculate a response target | `ResponseTargetError` |
| R-03 | Dispatch requires a qualified, available technician in the asset's zone | `NoTechnicianError` |
| R-04 | Energy assets require lock-out confirmation and a lock number before start | `LockoutRequiredError` |
| R-05 | Closure requires a matching repair record | `RepairRecordError` |
| R-06 | Repairs require cause, action and downtime; P1/P2 require root cause | `RepairRecordError` |
| R-07 | Repeat failures are detected within the configured 30-day window | Reporting result |
| R-08 | Parts issue cannot exceed available stock | `PartStockError` |
| R-09 | Work order transitions must follow the lifecycle order | `InvalidTransitionError` |

All custom exceptions inherit from `MaintenanceError`, which inherits from `ValueError`.

### 7.11 Test Scenarios

| Scenario | What it proves | Tests | Demo section |
|---|---|---|---|
| T-01 | Priority matrix and due-by targets | `tests/test_priority.py` | T-01 |
| T-02 | Dispatch by skill, shift, zone and workload | `tests/test_dispatch.py` | T-02 |
| T-03 | Work cannot start without lock-out confirmation | `tests/test_lockout.py` | T-03 |
| T-04 | Closure is rejected without a matching repair record | `tests/test_lifecycle.py`, `tests/test_repair.py` | T-04 |
| T-05 | MTTR average, period filtering and asset scope | `tests/test_mttr.py` | T-05 |
| T-06 | Repeat failure detected within 30 days | `tests/test_repeats.py` | T-06 |
| T-07 | P1/P2 response notifications | `tests/test_sla.py` | T-07 |
| T-08 | Parts stock consumption and cost charged to the work order | `tests/test_parts.py`, `tests/test_repair.py` | T-08 |

## 8. Setup and Installation

Open a terminal inside the project source directory:

```powershell
cd maintenance-work
```

Optional virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the development and test packages:

```powershell
python -m pip install -r requirements.txt
```

The runtime application itself uses only the Python standard library.

## 9. Running the Application

Run the CLI application:

```powershell
python cli.py
```

### 9.1 Quick Seeded Demo

Choose option `17` to run the full lifecycle against the sample data in `maintenance_data.json`:

```text
17
```

The demo runs the scenarios in this order:

```text
T-01 -> T-02 -> T-03 -> T-08 -> T-04 -> T-05 -> T-06 -> T-07
```

It uses 40 sample assets, 12 technicians, sample requests and work orders, repair records and spare stock. The demo is read-only and does not change the JSON file.

### 9.2 Manual Walkthrough with an Empty Session

Use this sequence to exercise the interactive menu from a clean session. The IDs below are session-only and do not come from `maintenance_data.json`.

1. **Add spare stock** - option `15`
   - Part number: `PART-100`
   - Quantity to add: `10`

2. **Register a technician** - option `4`
   - Technician ID: `T-100`
   - Skills: `electrical, mechanical`
   - Zone: `Zone 1`
   - Shift: `A`
   - On-call: `yes`
   - Absent: `no`

3. **Create a breakdown request** - option `1`
   - Asset ID: `A-100`
   - Asset zone: `Zone 1`
   - Asset criticality: `A`
   - Energy types: `electrical, mechanical`
   - Cause codes: `CAUSE-100, CAUSE-101`
   - Required skill: `electrical`
   - Reporter: `Operator 100`
   - Symptom: `Pump stopped`
   - Safety impact: `none`
   - Production impact: `none`

   This creates `REQ-001` and `WO-001`. The priority is `P2` because the asset criticality is `A`.

4. **View work orders** - option `3`
   - `WO-001` should now appear.
   - Before step 3, this view should show `No work orders found.`

5. **Assign a technician** - option `5`
   - Work order ID: `WO-001`
   - Current shift: `A`

6. **Confirm lock-out** - option `6`
   - Work order ID: `WO-001`
   - Lock number: `LOCK-001`

7. **Start the work order** - option `7`
   - Work order ID: `WO-001`

8. **Request parts** - option `8`
   - Work order ID: `WO-001`
   - Part number: `PART-100`
   - Quantity: `2`
   - Unit cost: `25`

9. **Resume the work order** - option `9`
   - Work order ID: `WO-001`

10. **Complete the work order** - option `10`
    - Work order ID: `WO-001`

11. **Close the work order** - option `11`
    - Work order ID: `WO-001`
    - Confirmed cause code: `CAUSE-100`
    - Repair action: `Replaced pump seal`
    - Downtime in minutes: `30`
    - Root cause: `Seal wear`
    - Closing technician: `T-100`

    Root cause is required because the work order is P2.

12. **View reports** - options `12`, `13` and `14`
    - Option `12`: MTTR report
      - Asset class: press Enter for all classes
      - From date: press Enter to skip
      - To date: press Enter to skip
      - Expected result: `1` closed work order and `Average Downtime (MTTR): 30.0 minutes`
    - Option `13`: repeat failure report
      - Expected result in this fresh session: `No repeat failures found.`
    - Option `14`: SLA check for a work order
      - Work order ID: `WO-001`
      - Expected result: `No SLA Breach.`

13. **View spare stock** - option `16`

14. **Exit** - option `0`

## 10. Data Storage

The sample dataset is stored in:

```text
maintenance_data.json
```

The committed sample file contains:

| Collection | Count |
|---|---|
| Assets | 40 |
| Technicians | 12 |
| Breakdown requests | 6 |
| Work orders | 6 |
| Part issues | 2 |
| Repair records | 2 |
| Spare stock items | 10 |

The sample work orders cover `new`, `assigned`, `in_progress`, `completed` and `closed` states. The sample data also includes a repeat failure on asset `A-004` with cause code `CAUSE-04`.

`storage.py` provides:

- `load_data()` - returns the six collections:
  `assets`, `requests`, `work_orders`, `technicians`, `part_issues`, `repair_records`
- `load_spare_stock()` - returns the spare stock dictionary separately
- `save_data()` - writes the six collections and spare stock to JSON

Datetime fields are stored as ISO strings and converted back to `datetime` objects when loaded.

The interactive menu is intentionally session-only. It does not read or modify `maintenance_data.json`. The file is used by the seeded demo in option `17` and by the seed script.

## 11. Environment Configuration

Configuration values are read from environment variables in `config.py`.

| Setting | Default | Purpose |
|---|---|---|
| `P1_RESPONSE_MIN` | `30` | P1 response target in minutes |
| `P2_RESPONSE_HOURS` | `2` | P2 response target in hours |
| `P3_RESPONSE_HOURS` | `8` | P3 response target in hours |
| `P4_RESPONSE_WORKDAYS` | `3` | P4 response target in working days |
| `REPEAT_WINDOW_DAYS` | `30` | Repeat failure detection window |

Example on PowerShell:

```powershell
$env:P1_RESPONSE_MIN = "45"
$env:REPEAT_WINDOW_DAYS = "60"
python cli.py
```

Configuration is read when the application starts. Restart the CLI after changing environment variables. Invalid integer values raise `ValueError`.

This project reads configuration directly from environment variables. No `.env` file is required.

## 12. Demo Seed Data

Run the seed script from the `maintenance-work` directory:

```powershell
python scripts/seed.py
```

Expected output:

```text
Seeded 40 assets, 12 technicians, 10 parts.
```

The seed script:

- Loads the existing `maintenance_data.json`.
- Preserves existing records.
- Tops up missing assets to 40.
- Tops up missing technicians to 12.
- Adds any missing standard spare-stock parts (`PART-001` to `PART-010`).
- Saves the updated JSON.
- Is idempotent, so running it twice does not duplicate records.

The seed script tops up master data and spare stock. It does not create new breakdown requests or work orders. The committed `maintenance_data.json` already includes the sample requests and work orders used by option `17`.

The generator helpers in `scripts/seed.py` remain available for deterministic test data:

- `generate_assets()`
- `generate_technicians()`
- `generate_parts()`
- `seed_data(seed=42)`

## 13. Testing

Run all tests:

```powershell
python -m pytest tests/ -q
```

Run tests with coverage:

```powershell
python -m pytest tests/ -q --cov=. --cov-report=term-missing
```

Run type checking:

```powershell
python -m mypy .
```

Check Python syntax:

```powershell
python -m compileall -q .
```

Latest verified results:

- **199 tests passed**
- **mypy: Success: no issues found in 49 source files**

The tests cover models, exceptions, decorators, configuration, JSON storage, seed data, breakdown requests, priority calculation, work order lifecycle, technician dispatch, lock-out validation, repair records, spare parts, MTTR, repeat failures, SLA monitoring, service wrappers and the CLI.

The test suite is offline and does not require network access.

## 14. Important Design Decisions

- JSON file storage is used for the Sprint 1 sample dataset.
- The interactive menu starts empty and keeps data in memory for the current run.
- The interactive menu is isolated from `maintenance_data.json` so the manual demo is not affected by preloaded records.
- Option `17` is the seeded lifecycle demo and reads the sample JSON read-only.
- `load_data()` returns six collections, while spare stock is loaded separately to keep the storage interface stable.
- Asset criticality (A, B or C) represents asset class for MTTR filtering.
- Dispatch requires a qualified technician in the asset's zone. Other-zone fallback is not implemented.
- On-call technicians are considered only for P1 breakdowns.
- Repeat failure detection uses the same asset and cause code within the configured window, based on work order closure times.
- Duplicate part entries are aggregated before stock validation, preventing negative stock.
- Parts are consumed when issued in the CLI and are not consumed a second time at closure.
- Repair records are stored as historical records and are not modified by the CLI after creation.
- The seeded generators use a deterministic random seed.
- The project has no external API client and no network dependency.

## 15. Known Limitations

- The interactive menu does not persist data between runs. Exiting discards the session.
- SLA notifications are generated inside the application only. External email and SMS integration are not configured.
- The project uses JSON file storage rather than a database.
- The CLI is single-user and has no authentication.
- Dispatch does not consider technicians from other zones.
- MTTR counts a closed work order without a repair record as zero downtime.
- P4 working-day targets skip weekends but do not model public holidays.
- Asset class is represented by criticality; there is no separate asset-class field.
- The seed script tops up master data and spare stock only. It does not generate breakdown requests or work orders.

## 16. Sprint 1 Status

Sprint 1 implementation is complete, including the CLI, breakdown management, priority calculation, work order lifecycle, technician dispatch, LOTO validation, repair records, spare parts management, MTTR reporting, repeat failure reporting, SLA monitoring, configuration, JSON storage, seed top-up and automated tests.

Latest verification:

- **199 tests passed**
- **mypy: Success: no issues found in 49 source files**

The project is ready for External Review #1.
