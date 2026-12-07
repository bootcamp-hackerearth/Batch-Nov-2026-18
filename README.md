# MFG-CP-06 - Breakdown & Corrective Work Order Management System

## 1. Project Details

- **Domain:** Manufacturing - Maintenance & Asset Management
- **Process Area:** Plant Reliability & Asset Care
- **Capstone Project ID:** MFG-CP-06
- **Programme:** G.A. Menon Academy - Engineering Programme

## 2. Problem Statement

Breakdown requests are reported to the maintenance desk through phone calls and recorded on paper. Because of this, response times vary and repair history is incomplete. Repeat breakdowns on the same machine are difficult to identify.

Slow repairs increase machine downtime, and missing repair history makes it difficult to identify recurring reliability problems.

## 3. Project Objectives

- Log every breakdown request electronically with priority and response targets.
- Record repair history against each asset for reliability analysis.
- Improve breakdown management through technician dispatch and work order tracking.
- Identify recurring failures and calculate Mean Time to Repair (MTTR).

## 4. Project Scope

- Breakdown request logging
- Breakdown prioritisation
- Technician dispatch
- Work order lifecycle management
- Lock-out Tag-out (LOTO) validation
- Repair recording and asset history
- Spare parts issue and stock management
- SLA monitoring
- MTTR calculation and filtering
- Repeat failure reporting

## 5. Technologies and Concepts

- Python 3
- Object-Oriented Programming (OOP): encapsulation, abstraction, inheritance and polymorphism
- Python dataclasses
- Decorators, closures and generators
- Functions and modules
- Exception handling and validation
- Type hints
- JSON file handling
- Environment configuration
- Pytest
- Mocking and coverage
- Git and GitHub
- Command-Line Interface (CLI)

## 6. Project Structure

The project source code is maintained inside the `maintenance-work` directory.

```text
MFG-CP-06/
|
|-- README.md
|-- .gitignore
|-- .gitattributes
|-- .env.example
|
|-- docs/
|   |-- user_stories.md
|
|-- maintenance-work/
    |-- cli.py
    |-- config.py
    |-- storage.py
    |
    |-- intake/
    |   |-- __init__.py
    |   |-- request.py
    |   |-- priority.py
    |
    |-- workorders/
    |   |-- __init__.py
    |   |-- lifecycle.py
    |   |-- dispatch.py
    |   |-- lockout.py
    |   |-- repair.py
    |   |-- parts.py
    |
    |-- reports/
    |   |-- __init__.py
    |   |-- mttr.py
    |   |-- repeats.py
    |
    |-- sla/
    |   |-- __init__.py
    |   |-- monitor.py
    |
    |-- scripts/
    |   |-- __init__.py
    |   |-- seed.py
    |   |-- seed_demo.py
    |
    |-- tests/
        |-- test_cli.py
        |-- test_maintenance.py
        |-- test_storage.py
        |-- test_config.py
        |-- test_python_concepts.py
```

## 6.1 Python Concepts Demonstrated in the Existing Modules

The following concepts are implemented inside the existing TDD modules. They do not add new maintenance features or change the business rules:

- **Decorator:** `require_status` in `workorders/lifecycle.py` applies the existing work-order state checks before lifecycle methods run.
- **Closure:** `create_workload_sort_key` in `workorders/dispatch.py` remembers the open-work-order counts and applies the existing workload/technician-ID ordering.
- **Generator:** `iter_closed_work_orders` in `reports/__init__.py` yields closed work orders one at a time for the existing reports.
- **Abstraction and inheritance:** `MaintenanceReport` defines the report interface; `MTTRReport` and `RepeatFailureReport` implement it in the existing report modules.
- **Polymorphism:** `run_report` calls the shared `generate()` method on either report type.
- **Encapsulation:** report classes keep their input data in underscore-prefixed attributes; `WorkOrder` methods continue to control valid lifecycle state changes.

The Sprint 1 application remains a pure-Python CLI. An HTTP `requests` integration is not added because it is not part of the Sprint 1 CLI requirements or the TDD algorithms for this build.

## 7. Main Features

### 7.1 Breakdown Request Management

- Create and view breakdown requests.
- Validate request details.
- Calculate priority based on safety impact, production impact and asset criticality.
- Calculate response deadlines.

### 7.2 Priority Matrix

The priority is calculated using the following rules:

| Condition | Priority |
|---|---|
| Safety impact is major OR production impact is line_down | P1 |
| Safety impact is minor OR production impact is partial | P2 |
| No safety impact and no production impact, with criticality A | P2 |
| No safety impact and no production impact, with other criticalities | P3 |
| All other combinations | P4 |

Response targets:

| Priority | Response Target |
|---|---|
| P1 | 30 minutes |
| P2 | 2 hours |
| P3 | 8 hours |
| P4 | 3 working days |

These values are configurable through environment settings.

### 7.3 Technician Dispatch

- Match technicians based on required skills.
- Consider technician shift and availability.
- Prefer technicians in the same zone.
- Select the technician with fewer open work orders.
- Use the lowest technician ID when open work order counts are equal.
- Support on-call technicians for P1 breakdowns.

**Dispatch design decision:**

If qualified, on-shift technicians are available in the same zone, the system selects from that group.

If no same-zone technician is available, the system considers other qualified and available technicians. This fallback helps avoid leaving a work order unassigned when a suitable technician is available elsewhere.

For P1 breakdowns, an on-call technician can be considered when no normal shift candidates are available.

### 7.4 Work Order Management

Work order states:

- new
- assigned
- in_progress
- waiting_parts
- completed
- closed

The application supports:

- Assign technicians.
- Start work orders.
- Request parts.
- Resume work orders.
- Complete work orders.
- Close work orders with valid repair records.

### 7.5 Lock-out Tag-out (LOTO)

- Require lock-out confirmation for assets with electrical, mechanical or hydraulic energy types.
- Validate the lock number before starting work.
- Prevent work from starting without the required lock-out confirmation.

### 7.6 Repair Recording

- Record cause code, action taken and downtime.
- Validate cause codes against the asset's cause code list.
- Require root cause details for P1 and P2 breakdowns.
- Keep repair records immutable after creation.

### 7.7 Spare Parts Management

- Maintain spare stock quantities.
- Add new spare parts and increase existing stock.
- Issue parts against eligible work orders.
- Validate available stock before issuing parts.
- Reduce stock after a successful issue.
- Calculate individual part cost and total parts cost for a work order.
- Save spare stock and part issue records in JSON storage.

### 7.8 Reports and Monitoring

**MTTR Report**

MTTR is calculated using:

MTTR = Total Downtime Minutes / Number of Closed Work Orders

The report includes only closed work orders with repair records.

The report supports:
- All assets.
- Asset class filtering.
- From-date filtering.
- To-date filtering.
- Combined asset class and date filtering.

For this Sprint 1 implementation, **asset class is represented by asset criticality (A, B or C)**.

Date filters include both the selected start date and end date.

**Repeat Failure Report**

A repeat failure is identified when:
- The asset is the same.
- The cause code is the same.
- Two closed work orders have associated request creation dates within the configured 30-day window.

**SLA Monitoring**

- Monitor P1 and P2 response targets.
- Generate supervisor notification messages when the applicable response target is missed.

## 8. Setup and Installation

Open a terminal inside the project source directory:

```powershell
cd maintenance-work
```

Install the required packages:

```powershell
python -m pip install pytest pytest-cov mypy requests
```

## 9. Running the Application

Run the CLI application:

```powershell
python cli.py
```

The application provides these menu options:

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
0. Exit

## 10. Data Storage

Application data is stored in:

```text
maintenance_data.json
```

The file is created automatically when data is saved.

The application stores:

- Assets
- Breakdown requests
- Work orders
- Technicians
- Parts issues
- Repair records
- Spare stock

This Sprint 1 CLI implementation uses JSON file persistence.

The `load_data()` function continues to return the existing six data collections. Spare stock is loaded separately to maintain compatibility with older JSON files.

## 11. Environment Configuration

Configuration values are maintained in `config.py`.

The project supports environment variables and an optional `.env` file in the project root.

Default settings:

| Setting | Default |
|---|---|
| DATABASE_URL | postgresql://localhost/maintenance |
| P1_RESPONSE_MIN | 30 |
| P2_RESPONSE_HOURS | 2 |
| P3_RESPONSE_HOURS | 8 |
| P4_RESPONSE_WORKDAYS | 3 |
| REPEAT_WINDOW_DAYS | 30 |

The `.env.example` file contains the configuration keys and example values.

Create a `.env` file from `.env.example` when custom settings are required.

The `.env` file is excluded from Git using `.gitignore`.

Actual environment variables take precedence over values loaded from `.env`.

## 12. Demo Seed Data

The project includes a seed script to generate demonstration data.

Run from the `maintenance-work` directory:

```powershell
python -m scripts.seed
```

The seed script generates:

- 40 assets
- 12 technicians
- 3 zones
- 300 historical demo breakdowns

### 12.1 Clean Demo Data

To create a separate clean dataset for demonstrating the CLI:

Run from the `maintenance-work` directory:

```powershell
$env:MAINTENANCE_DATA_FILE = "demo_data.json"
python -m scripts.seed_demo
```

The script creates:
- 40 assets
- 12 technicians
- 12 spare parts
- 0 breakdown requests
- 0 work orders

The demo dataset is stored separately in `demo_data.json`, leaving the main `maintenance_data.json` unchanged.

Run the application using:

```powershell
python cli.py
```

## 13. Testing

Run all unit tests:

```powershell
python -m pytest -v
```

Run tests with coverage:

```powershell
python -m pytest -v --cov=. --cov-report=term-missing
```

Run type checking:

```powershell
python -m mypy .
```

Check Python syntax:

```powershell
python -m compileall -q .
```

The project tests cover breakdown requests, priority calculation, work order lifecycle, technician dispatch, lock-out validation, repair records, spare parts, MTTR, repeat failures, SLA monitoring, configuration and JSON storage.

Latest verified test result: **89 tests passed**.

Latest verified type-checking result: **Success: no issues found in 24 source files**.

## 14. Important Design Decisions

- JSON file storage is used for the Sprint 1 CLI implementation.
- Spare stock is stored separately while maintaining the existing six-value `load_data()` return structure.
- Asset criticality (A, B or C) represents asset class for MTTR filtering.
- Same-zone eligible technicians are preferred. Other-zone technicians are considered when no same-zone candidate is available.
- Repeat failure is based on the same asset and cause code within the configured 30-day window.
- Repair records are immutable after creation.
- Demonstration data is generated using a deterministic random seed.

## 15. Known Limitations

- External email and SMS integration is not configured.
- SLA monitoring generates supervisor notification messages within the application.

## 16. Sprint 1 Status

Sprint 1 implementation is complete, including the CLI, breakdown management, priority calculation, work order lifecycle, technician dispatch, LOTO validation, repair records, spare parts management, MTTR reporting, repeat failure reporting, SLA monitoring, configuration, JSON persistence and automated tests.

The project is ready for External Review #1.