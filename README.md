# MFG-CP-06 — Breakdown & Corrective Work Order Management System

> **Domain:** Manufacturing · Maintenance & Asset Management
>
> **Process Area:** Plant Reliability & Asset Care
>
> **Capstone Project ID:** MFG-CP-06
>
> **Programme:** G.A. Menon Academy — Engineering Programme

---

## Overview

Sprint 2 exposes the **MFG-CP-06** maintenance workflow as a modular Flask REST API backed by MySQL (`mysql+pymysql`) and SQLAlchemy. It covers breakdown intake, priority and SLA due-date calculation, technician dispatch, Lockout/Tagout (LOTO) start validation, spare parts issuance, work-order completion and closure with repair records, and MTTR / repeat-failure reporting.

## Repository Structure

- `maintenance-work/api/` — Flask app factory (`app.py`), SQLAlchemy models (`models.py`), REST routes (`routes.py`), entrypoint (`run.py`), and seed scripts (`seed_all.py`, `seed_assets.py`, `seed_breakdowns.py`, `seed_technicians.py`)
- `maintenance-work/intake/` — Priority matrix, SLA calculation, and breakdown payload validation
- `maintenance-work/workorders/` — Dispatch selection, lifecycle transitions, LOTO checks, parts parsing, and close validation
- `maintenance-work/sla/` — SLA breach monitoring
- `maintenance-work/reports/` — MTTR and repeat-failure aggregation
- `maintenance-work/tests/` — `pytest` unit and API test suites
- `postman/` — API collections and request definitions for verification

## Setup & Database Reset

1. Create and activate the virtual environment, then install dependencies:
   `python3 -m venv .venv && source .venv/bin/activate && pip install -r maintenance-work/requirements.txt`
2. Configure `DATABASE_URL` and `TEST_DATABASE_URL` pointing to MySQL on `127.0.0.1:3306` (`mfg_cp06_db` and `mfg_cp06_test_db`). Keep credentials out of Git.
3. Seed the plural tables (`assets`, `technicians`, `breakdown_requests`, `work_orders`, `part_issues`, `repair_records`):
   `DATABASE_URL="mysql+pymysql://root:<password>@127.0.0.1:3306/mfg_cp06_db" PYTHONPATH=maintenance-work python -m api.seed_all`

## Running the API

`DATABASE_URL="mysql+pymysql://root:<password>@127.0.0.1:3306/mfg_cp06_db" PYTHONPATH=maintenance-work python -m api.run`

Default base URL: `http://127.0.0.1:5000/api/v1`

## API Endpoints

- `GET /api/v1/health` — Health check
- `POST /api/v1/breakdowns` — Create breakdown request and initial `new` work order
- `GET /api/v1/work-orders` — List work orders (supports `?status=`)
- `POST /api/v1/work-orders/<wo_id>/assign` — Assign a qualified technician
- `POST /api/v1/work-orders/<wo_id>/start` — Start work order (enforces LOTO for energized assets)
- `POST /api/v1/work-orders/<wo_id>/parts` — Issue spare parts
- `POST /api/v1/work-orders/<wo_id>/complete` — Mark work order `completed` (requires `action_taken`)
- `POST /api/v1/work-orders/<wo_id>/close` — Close work order and persist `RepairRecord`
- `GET /api/v1/reports/mttr` — Mean time to repair (supports `?asset_class=`)
- `GET /api/v1/reports/repeats` — Repeat failures within window (supports `?days=`)

## Verification

- `TEST_DATABASE_URL="mysql+pymysql://root:<password>@127.0.0.1:3306/mfg_cp06_test_db" PYTHONPATH=maintenance-work python -m pytest -v`
- `PYTHONPATH=maintenance-work python -m mypy --ignore-missing-imports --python-version 3.9 maintenance-work/api maintenance-work/intake maintenance-work/reports maintenance-work/sla maintenance-work/workorders`
