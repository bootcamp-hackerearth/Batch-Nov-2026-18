# MFG-CP-06 – Breakdown & Corrective Work Order Management System

## 1. Project Details

- **Domain:** Manufacturing – Maintenance & Asset Management
- **Process Area:** Plant Reliability & Asset Care
- **Capstone Project ID:** MFG-CP-06
- **Programme:** G.A. Menon Academy – Engineering Programme

## 2. Problem Statement

Breakdown requests are currently reported to the maintenance desk through phone calls and recorded on paper. Because of this, response times vary and repair history is incomplete. Repeat breakdowns on the same machine are difficult to identify.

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
- Parts issue recording
- SLA monitoring
- MTTR calculation
- Repeat failure reporting

## 5. Technologies and Concepts

- Python 3
- Object-Oriented Programming (OOP)
- Python dataclasses
- Functions and modules
- Exception handling and validation
- Type hints
- JSON file handling
- Pytest
- Mocking
- Git and GitHub
- Command-Line Interface (CLI)

## 6. Project Structure

The project source code is maintained inside the `maintenance-work` directory.

```text
MFG-CP-06/
│
├── README.md
│
└── maintenance-work/
    ├── cli.py
    ├── config.py
    ├── storage.py
    │
    ├── intake/
    │   ├── __init__.py
    │   ├── request.py
    │   └── priority.py
    │
    ├── workorders/
    │   ├── __init__.py
    │   ├── lifecycle.py
    │   ├── dispatch.py
    │   ├── lockout.py
    │   ├── repair.py
    │   └── parts.py
    │
    ├── reports/
    │   ├── __init__.py
    │   ├── mttr.py
    │   └── repeats.py
    │
    ├── sla/
    │   ├── __init__.py
    │   └── monitor.py
    │
    ├── scripts/
    │   └── seed.py
    │
    ├── tests/
    │   ├── test_cli.py
    │   ├── test_maintenance.py
    │   └── test_storage.py
    │
    └── api/
```

## 7. Main Features

### Breakdown Request Management
- Create and view breakdown requests.
- Validate request details.
- Calculate priority based on safety impact, production impact and asset criticality.
- Calculate response deadlines.

### Technician Dispatch
- Match technicians based on required skills.
- Consider technician shift and availability.
- Prefer technicians in the same zone.
- Select the technician with fewer open work orders.
- Support on-call technicians for P1 breakdowns.

### Work Order Management
- Assign technicians.
- Track work order status.
- Start, request parts, resume and complete work orders.
- Close work orders only after valid repair records are provided.

### Lock-out Tag-out
- Require lock-out confirmation for assets with electrical, mechanical or hydraulic energy types.
- Validate the lock number before starting work.

### Repair Recording
- Record cause code, action taken and downtime.
- Validate cause codes against the asset's cause code list.
- Require root cause details for P1 and P2 breakdowns.

### Reports and Monitoring
- Calculate MTTR.
- Identify repeat failures within a 30-day period.
- Check SLA deadlines for P1 and P2 work orders.

### Data Persistence
- Store project data in a JSON file.
- Restore saved records when the application restarts.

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

The application provides menu options to:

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

This project uses JSON file persistence for the CLI implementation.

## 11. Demo Seed Data

The project includes a seed script to generate demonstration data.

Run:

```powershell
python -m scripts.seed
```

The seed script generates:

- 40 assets
- 12 technicians
- 300 historical demo breakdowns

The generated historical records support MTTR and repeat failure demonstrations.

These records are synthetic demonstration data, not actual plant maintenance records.

## 12. Running Tests

Run all project tests:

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

Check Python files for compilation errors:

```powershell
python -m compileall -q .
```

## 13. Known Limitations

The following requirements remain to be completed:

- MTTR filtering by asset class and reporting period.
- Spare stock reduction and work order cost charging when parts are issued.

External email or SMS notification integration is also not configured; the current SLA functionality generates supervisor notification messages.

## 14. Project Status

Sprint 1 implementation is in progress towards final verification.

The remaining requirements will be completed and tested before the Sprint 1 external review.