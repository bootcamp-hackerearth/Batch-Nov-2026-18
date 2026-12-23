# MFG-CP-06 — Breakdown & Corrective Work Order Management API

Flask + SQLAlchemy + MySQL REST API for logging shop-floor breakdowns, assigning priority and technicians, enforcing lock-out tag-out (LOTO), recording parts and repair history, monitoring SLAs, and reporting MTTR and repeat failures.

---

## Project Structure

```text
maintenance-work/
├── app.py                     # Flask entry point
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variable template
├── api/
│   ├── __init__.py            # Flask app factory, Flask-Migrate, CORS & JSON error handlers
│   ├── config.py              # Environment config classes (Development, Testing, Production)
│   ├── db.py                  # SQLAlchemy & Migrate instances
│   ├── routes.py              # Blueprints: breakdowns, work_orders, reports (/api/v1)
│   └── models/                # SQLAlchemy models & relationships (6 tables)
├── intake/                    # F-01 request intake, F-02 priority matrix
├── workorders/                # F-03 lifecycle, F-04 dispatch, F-05 LOTO, F-06 repair & parts
├── reports/                   # F-07 MTTR, repeat failures & asset_status correlated subqueries
├── sla/                       # F-08 background SLA monitor
├── sql/                       # Standalone MySQL DDL scripts
├── migrations/                # Flask-Migrate / Alembic migrations
├── scripts/seed.py            # Seed data (40 assets, 12 technicians, 300 breakdowns, seed 42)
├── tests/                     # Automated pytest acceptance tests (T-01 – T-08 + subqueries)
└── postman/                   # Exported Postman v2.1 collection (maintenance_work.postman_collection.json)
```

---

## Setup & Run

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables**
   Copy `.env.example` to `.env` and update your MySQL credentials and secret key:
   ```env
   DATABASE_URL=mysql+pymysql://user:password@localhost:3306/maintenance
   SECRET_KEY=your-secret-key
   P1_RESPONSE_MIN=30
   P2_RESPONSE_HOURS=2
   P3_RESPONSE_HOURS=8
   P4_RESPONSE_WORKDAYS=3
   REPEAT_WINDOW_DAYS=30
   CORS_ORIGIN=http://localhost:3000
   ```

3. **Create MySQL database & run migrations**
   ```sql
   CREATE DATABASE maintenance;
   ```
   ```bash
   python -m flask --app app db upgrade
   python scripts/seed.py
   ```

4. **Start the API server**
   ```bash
   python app.py
   ```
   Base URL: `http://127.0.0.1:5000`

---

## API Reference (`/api/v1`)

| Method | Path | Request Body / Query | Success | Errors |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/breakdowns` | `{asset_id, reported_by, symptom, safety_impact, production_impact}` | `201 {request_id, wo_id, priority, due_by}` | `422` invalid impact value or symptom > 500 chars |
| `GET` | `/api/v1/work-orders` | `?status=new&priority=P1` | `200 [work_order]` | — |
| `POST` | `/api/v1/work-orders/{wo_id}/assign` | `{tech_id?, shift?}` | `200 {technician_id}` | `409` no qualified technician available |
| `POST` | `/api/v1/work-orders/{wo_id}/start` | `{lock_out_confirmed, lock_number}` | `200 {status: "in_progress"}` | `422` lock-out required for energy assets |
| `POST` | `/api/v1/work-orders/{wo_id}/parts` | `{part_no, qty, unit_cost}` | `201 {part_issue_id, total_cost, remaining_stock}` | `422` qty below 1, unknown part, or insufficient stock |
| `POST` | `/api/v1/work-orders/{wo_id}/complete` | `{action_taken}` | `200 {status: "completed"}` | `409` not `in_progress` |
| `POST` | `/api/v1/work-orders/{wo_id}/close` | `{cause_code, downtime_min, root_cause_text?}` | `200 {status: "closed"}` | `422` missing record, invalid `cause_code`, or missing `root_cause_text` for P1/P2 |
| `GET` | `/api/v1/reports/mttr` | `?asset_class=&from=&to=` | `200 {mttr_min, count}` | — |
| `GET` | `/api/v1/reports/repeats` | `?days=30` | `200 [{asset_id, cause_code, wo_ids}]` | — |

### SLA Monitoring (Background Trigger)
Run `sla.monitor.check_sla_breaches()` on a schedule (e.g., cron every minute) inside an app context to automatically push supervisor alerts (`send_supervisor_alert`) for unstarted `P1` work orders past 30 minutes (`P1_breach`) and 2 hours (`P2_escalation`).

---

## Testing

### Pytest (Acceptance Tests `T-01` – `T-08`)
```bash
python -m pytest -v
```
Runs all 9 pytest tests (`T-01`–`T-08` plus correlated subquery checks) against an isolated test DB (or set `TEST_DATABASE_URL` to run against MySQL).

### Postman Collection
Import `postman/maintenance_work.postman_collection.json` into Postman, ensure Flask + MySQL are running, and execute via the Collection Runner against `{{base_url}}`.

---

## Design Decisions

- **Priority matrix:** Uses `safety_impact` (`none`, `minor`, `major`), `production_impact` (`none`, `partial`, `line_down`), and `asset.criticality` (`A`, `B`, `C`) across 4 levels (`P1`–`P4`) with response targets of 30 min, 2 hrs, 8 hrs, and 3 working days.
- **Dispatch rule:** Filters by required skill and shift (with `on_call` fallback for `P1`), then prefers technicians in the **same zone** as the asset, breaking ties by **fewest open work orders** and **lowest `tech_id`**.
- **Repeat failure window:** Counts 2 or more closed work orders matching the same `(asset_id, cause_code)` within a configurable rolling window (default `REPEAT_WINDOW_DAYS=30`).

---

## Requirements Traceability Matrix

| Requirement | Description | Test IDs | Status |
| :--- | :--- | :--- | :--- |
| **BR-01** | Every breakdown must be logged with time, asset, and symptom | `T-01`, `T-07` | Passed |
| **BR-02** | Work priority must follow the plant's safety and production impact matrix | `T-01`, `T-02` | Passed |
| **BR-03** | Repair history must be recorded against the asset | `T-03`, `T-04`, `T-05`, `T-06`, `T-08` | Passed |
