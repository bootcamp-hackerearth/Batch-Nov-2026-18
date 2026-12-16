# MFG-CP-06 — Sprint 2 Project Kanban (`feature/POD18_AnnaMathews_Project_Sprint2`)

Branch-scoped Kanban tracker for **Anna Mathews (POD 18)** — Sprint 2 Backlog (`W4D1`–`W5D5`).

## Kanban Board

| Todo | In Progress | Completed |
| :--- | :--- | :--- |
| | | **`S2-T03` (W4D1):** MySQL tables & SQLAlchemy models — `asset`, `breakdown_request` (`f8b181b`) |
| | | **`S2-T06` (W4D2):** MySQL tables & SQLAlchemy models — `work_order`, `technician` (`dd63712`) |
| | | **`S2-T09` (W4D3):** MySQL tables & SQLAlchemy models — `repair_record`, `part_issue` (`186b28d`) |
| | | **`S2-T12` (W4D4):** `POST /api/v1/breakdowns` (`201`, `422`) & `GET /api/v1/work-orders` (`698b8cb`) |
| | | **`S2-T15` (W4D5):** `POST /api/v1/work-orders/<wo_id>/assign` (`409`) & `/start` LOTO (`422`) (`0534c9d`) |
| | | **`S2-T18` (W5D1):** `POST /api/v1/work-orders/<wo_id>/parts` (`422`) & `/complete` (`409`) (`8dc5020`) |
| | | **`S2-T21` (W5D2):** `POST /api/v1/work-orders/<wo_id>/close` (`422` checks) & `GET /api/v1/reports/mttr` (`b64f4f0`) |
| | | **`S2-T24` (W5D3):** `GET /api/v1/reports/repeats?days=30` & automated `T-01`, `T-02` (`e6ad094`) |
| | | **`S2-T27` (W5D4):** Automated acceptance tests `T-03` to `T-08` & Sprint 2 cleanup (`23eca39`) |
| | | **`S2-T30` (W5D5 — Completed):** `Flask-Migrate` migrations, `.env` config, CORS, Postman collection, API `README` |

---

## Task Checklist

### Completed (`10 / 10`)
- [x] **S2-T03 (W4D1):** `asset` & `breakdown_request` MySQL DDL + SQLAlchemy models ([schema.sql](../maintenance-work/schema.sql), [db_models.py](../maintenance-work/db_models.py))
- [x] **S2-T06 (W4D2):** `work_order` & `technician` MySQL DDL + SQLAlchemy models
- [x] **S2-T09 (W4D3):** `repair_record` & `part_issue` MySQL DDL + SQLAlchemy models
- [x] **S2-T12 (W4D4):** Flask app factory, `POST /api/v1/breakdowns`, `GET /api/v1/work-orders` ([breakdowns.py](../maintenance-work/api/routes/breakdowns.py))
- [x] **S2-T15 (W4D5):** `POST /api/v1/work-orders/<wo_id>/assign` & `/start` ([work_orders.py](../maintenance-work/api/routes/work_orders.py))
- [x] **S2-T18 (W5D1):** `POST /api/v1/work-orders/<wo_id>/parts` & `/complete`
- [x] **S2-T21 (W5D2):** `POST /api/v1/work-orders/<wo_id>/close` & `GET /api/v1/reports/mttr` ([reports.py](../maintenance-work/api/routes/reports.py))
- [x] **S2-T24 (W5D3):** `GET /api/v1/reports/repeats?days=30` & automated `T-01`, `T-02` API tests ([test_s2_api.py](../maintenance-work/tests/test_s2_api.py))
- [x] **S2-T27 (W5D4):** Automated acceptance tests `T-03` to `T-08` & Sprint 2 schema/scope cleanup ([test_s2_api.py](../maintenance-work/tests/test_s2_api.py))
- [x] **S2-T30 (W5D5):** `Flask-Migrate` migrations, `.env` config, CORS, Postman collection, API `README` ([migrations](../maintenance-work/migrations), [README.md](../maintenance-work/README.md))

### In Progress (`0 / 10`)
- None

### Todo (`0 / 10`)
- None
