# Sprint 1 User Stories & Traceability Matrix (MFG-CP-06)

## User Stories (S1-T06)

1. **F-01 — Breakdown Request:** As an operator, I want to log a breakdown with `asset_id`, `reported_by`, `symptom` (up to 500 chars), `safety_impact`, and `production_impact` so every fault is tracked centrally.
2. **F-02 — Priority Matrix:** As a maintenance planner, I want priority (`P1`–`P4`) and `due_by` set automatically from impact and asset criticality, and locked once closed (`R-01`, `R-02`).
3. **F-03 — Work Order Lifecycle:** As a supervisor, I want work orders to move strictly through `new -> assigned -> in_progress <-> waiting_parts -> completed -> closed`.
4. **F-04 — Technician Dispatch:** As a dispatcher, I want to assign an on-shift technician with the required skill, preferring same zone and fewest open jobs, with `P1` on-call override (`R-03`).
5. **F-05 — Lock-Out Tag-Out (LOTO):** As a safety officer, I want electrical, mechanical, and hydraulic assets blocked from starting until `lock_out_confirmed=True` and `lock_number` is recorded (`R-04`).
6. **F-06 — Repair Record & Parts:** As a technician, I want spare parts deducted from stock on issue and work order closure blocked unless a valid repair record (`cause_code`, `downtime_min >= 0`, `root_cause_text` for `P1`/`P2`) is provided (`R-05`, `R-06`).
7. **F-07 — Metrics (MTTR & Repeats):** As a plant manager, I want MTTR per asset class/period and repeat failures within 30 days (`R-07`).
8. **F-08 — SLA Monitoring:** As a maintenance supervisor, I want an alert if a `P1` work order is not started within 30 minutes (and escalated at 2 hours).

## Traceability Matrix

| Requirement / Rule | Test ID | Status |
| :--- | :--- | :--- |
| F-01, F-02, R-01, R-02 | T-01 (`test_t01_priority_matrix`) | Done |
| F-03, F-04, R-03 | T-02 (`test_t02_dispatch`) | Done |
| F-05, R-04 | T-03 (`test_t03_lockout_required`) | Done |
| F-06, R-05, R-06 | T-04 (`test_t04_close_without_record`) | Done |
| F-07 (MTTR) | T-05 (`test_t05_mttr_example`) | Done |
| F-07, R-07 (Repeats) | T-06 (`test_t06_repeat_failure`) | Done |
| F-08 (SLA) | T-07 (`test_t07_sla_notification`) | Done |
| F-06 (Parts) | T-08 (`test_t08_parts_consumption`) | Done |
