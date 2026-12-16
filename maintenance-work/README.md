# MFG-CP-06 — Breakdown & Corrective Work Order Management (Sprint 2)

## Problem Statement
Breakdown requests on the shop floor are currently phoned in and recorded on paper, causing inconsistent response times, incomplete repair history, and missed repeat failures. This system logs breakdown requests, assigns priority (`P1`–`P4`), dispatches qualified technicians, enforces Lock-Out Tag-Out (LOTO) safety, tracks spare parts, persists records in SQLite/MySQL via SQLAlchemy + Flask-Migrate, and exposes a REST API for work orders, MTTR, and 30-day repeat failures.

## Folder Structure
```text
maintenance-work/
  config.py                 # Env config (DATABASE_URL, SECRET_KEY, SLA targets, REPEAT_WINDOW_DAYS)
  db.py                     # SQLAlchemy engine, Base, and session factory
  db_models.py              # ORM models for all 6 tables (Asset..PartIssue)
  schema.sql                # Raw MySQL 8.4 DDL matching the ORM models
  run.py                    # Flask entrypoint (`flask --app run ...`)
  postman_collection.json   # Postman v2.1 collection for all endpoints
  migrations/               # Flask-Migrate (Alembic) migration scripts
  api/
    __init__.py             # Flask app factory, SQLAlchemy + Migrate wiring
    routes/
      breakdowns.py         # POST /api/v1/breakdowns
      work_orders.py        # List, assign, start, parts, complete, close routes
      reports.py            # GET /api/v1/reports/mttr & /repeats
  intake/                   # F-01 & F-02 breakdown intake & priority matrix
  workorders/               # F-03..F-06 lifecycle, dispatch, LOTO, parts, repair close
  reports/                  # F-07 MTTR & repeat failure calculations
  sla/                      # F-08 P1 SLA monitor & webhook alerts
  tests/
    test_maintenance.py     # Domain unit & acceptance tests (T-01..T-08)
    test_s2_models.py       # Sprint 2 ORM constraint & schema tests
    test_s2_api.py          # Sprint 2 API & end-to-end acceptance tests (T-01..T-08)
```

## Setup & Environment
1. Copy `.env.example` to `.env` and fill in your credentials (never commit `.env`):
   ```ini
   DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/maintenance_db
   SECRET_KEY=replace-with-a-long-random-secret
   SLA_ALERT_URL=https://jsonplaceholder.typicode.com/posts
   ```
   *(If `DATABASE_URL` is not set, `config.py` defaults to `sqlite:///maintenance.db`.)*

2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

3. Apply database migrations (`Flask-Migrate` / Alembic) and seed plant data (40 assets, 12 technicians):
   ```powershell
   flask --app run db upgrade
   flask --app run seed
   ```

4. Run the Flask development server:
   ```powershell
   flask --app run run --debug
   ```

5. Run tests & static type checks:
   ```powershell
   pytest -v
   mypy db.py db_models.py config.py run.py api/
   ```

## BRD Traceability & Design Decisions

| Requirement / Feature | Rule / Target | Automated Test Coverage |
| :--- | :--- | :--- |
| **BR-01 / F-01** Breakdown intake | Symptom <= 500 chars, impact enums | `test_s2_t12_breakdown_and_work_order_list` |
| **BR-02 / F-02 / R-01, R-02** Priority matrix & SLAs | `P1` 30m, `P2` 2h, `P3` 8h, `P4` 3 workdays | `test_t01_priority_matrix`, `test_t01_priority_matrix_via_api` |
| **F-03 / F-04 / R-03** Lifecycle & Dispatch | Skill, active shift (`P1` on-call fallback), same zone, min load | `test_t02_dispatch`, `test_t02_dispatch_via_api` |
| **F-05 / R-04** Lock-out Tag-out | `422` without `lock_out_confirmed=true` on energy assets | `test_t03_lockout_required`, `test_t03_loto_and_t08_parts_via_api` |
| **BR-03 / F-06 / R-05, R-06** Repair record & Parts | Valid `cause_code`, `downtime_min >= 0`, `P1`/`P2` root cause | `test_t04_close_guards_and_status_errors`, `test_t08_parts_consumption` |
| **F-07 / R-07** MTTR & 30-day repeats | MTTR per asset class/date + `(asset_id, cause_code)` <= 30d | `test_t05_mttr_report_and_filtering`, `test_t06_repeat_failures_and_t07_sla_notification` |
| **F-08** P1 SLA alert | Notify supervisor if `P1` not started within 30m / 2h | `test_t07_sla_notification`, `test_t06_repeat_failures_and_t07_sla_notification` |

## REST API Endpoints (TDD Section 14)

| Method | Endpoint | Purpose | Success |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/breakdowns` | Log breakdown & auto-create `WorkOrder` (`P1`–`P4`) | `201 {request_id, wo_id, priority, due_by}` |
| `GET` | `/api/v1/work-orders` | List work orders (filter `?status=&priority=`) | `200 [...]` |
| `POST` | `/api/v1/work-orders/<wo_id>/assign` | Assign qualified technician (auto or `tech_id`) | `200 {technician_id}` |
| `POST` | `/api/v1/work-orders/<wo_id>/start` | Enforce LOTO (`R-04`) and move to `in_progress` | `200 {status}` |
| `POST` | `/api/v1/work-orders/<wo_id>/parts` | Record spare part consumption on active order | `201 {part_issue_id}` |
| `POST` | `/api/v1/work-orders/<wo_id>/complete` | Mark repair complete with `action_taken` | `200 {status}` |
| `POST` | `/api/v1/work-orders/<wo_id>/close` | Validate repair record (`R-05`, `R-06`) & close order | `200 {status}` |
| `GET` | `/api/v1/reports/mttr` | MTTR report (`?asset_class=&from=&to=`) | `200 {mttr_min, count}` |
| `GET` | `/api/v1/reports/repeats` | Repeat failures (`?days=30`) | `200 [{asset_id, cause_code, wo_ids}]` |

Import `postman_collection.json` in Postman to test every route interactively.
