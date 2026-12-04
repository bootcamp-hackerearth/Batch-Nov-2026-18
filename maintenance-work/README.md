# Breakdown & Corrective Work Order Management (`MFG-CP-06`)

> **Domain:** Manufacturing · Maintenance & Asset Management  
> **Process Area:** Plant Reliability & Asset Care  
> **Document ID:** `MFG-CP-06-PS` | **Version:** 1.0 — Draft | **Date:** 11 Nov 2026  
> **Author:** G.A. Menon Academy — Engineering Programme

---

## 1. Overview & Background

Manufacturing covers the conversion of raw materials and components into finished goods across discrete and process industries, connecting enterprise planning with machines and people on the factory floor. Maintenance and asset management keep equipment available, safe, and within performance limits over its lifecycle. Because unplanned downtime is one of the most expensive events in manufacturing, maintenance systems are judged by how well they prevent failures and how quickly they recover from them.

### Problem Statement

Breakdown requests are phoned to the maintenance desk and written on paper, so response times vary and repair history is incomplete. Repeat breakdowns on the same machine are hard to spot.

### Impact & Root Causes

* **Impact:** Slow repairs extend downtime, and missing history hides chronic reliability problems.
* **Root Causes:**
  * No central request logging
  * Repair details not recorded against the asset
  * No response time targets or priorities

---

## 2. Stakeholders

| Stakeholder | Primary Need |
| :--- | :--- |
| **Operators** | Quick breakdown reporting |
| **Maintenance technicians** | Clear job details and history |
| **Plant manager** | Downtime visibility |

---

## 3. Objectives, Scope & Success Measures

### Objectives

* Log every breakdown request electronically with priority and response targets.
* Record repair history against each asset for reliability analysis.

### Scope Overview

* Breakdown request logging, prioritisation, and dispatch.
* Repair recording, root cause analysis, and asset history.

### Assumptions

* Assets are registered with unique identifiers.

### Success Measures

* **Mean Time to Repair (MTTR)** for critical assets: reduction against baseline.
* **Breakdown responses** within target time: above **90%**.
* **Repeat failures** on the same asset within **30 days**: reduction.

---

## 4. Features & Project Architecture

This system logs requests with priority from a defined matrix, dispatches technicians by skill and location, enforces safety lock-out checks, records repair history against each asset, and reports MTTR and repeat failures.

```text
maintenance-work/
├── intake/
│   ├── request.py       # F-01: Breakdown request intake
│   └── priority.py      # F-02, R-01, R-02: Priority and response targets
├── workorders/
│   ├── lifecycle.py     # F-03: Work order state transitions
│   ├── dispatch.py      # F-04, R-03: Technician dispatch
│   ├── lockout.py       # F-05, R-04: Lock-out/tag-out safety
│   ├── repair.py        # F-06, R-05, R-06: Repair record and closure
│   └── parts.py         # F-06: Spare parts stock consumption
├── reports/
│   ├── mttr.py          # F-07: Mean Time to Repair
│   └── repeats.py       # F-07, R-07: Repeat failure detection
├── sla/
│   └── monitor.py       # F-08: SLA response monitoring
├── services/
│   ├── intake.py        # IntakeService: F-01, F-02
│   ├── work_orders.py   # WorkOrderService: F-03 to F-06
│   ├── reporting.py     # ReportService: F-07
│   └── sla.py           # SlaService: F-08
├── api/
│   └── client.py        # Public JSON API practice client
├── scripts/
│   └── seed.py          # Batch data generators (40 assets, 12 technicians)
├── tests/               # T-01 to T-08 pytest suite
├── models.py            # Dataclass table models
├── exceptions.py        # Business-rule exception hierarchy
├── decorators.py        # @timed and @logged service decorators
├── config.py            # Response targets and repeat window
├── cli.py               # End-to-end demo
└── requirements.txt
```

### Table Models

All six table classes are dataclasses in `models.py`. Validation runs in `__post_init__`.

| Table | Class | Notes |
| :--- | :--- | :--- |
| Asset | `Asset` | Criticality, energy types, cause codes |
| Breakdown request | `BreakdownRequest` | Priority and creation time |
| Work order | `WorkOrder` | Lifecycle status, timestamps, parts cost |
| Technician | `Technician` | Skills, zone, shift, on-call |
| Repair record | `RepairRecord` | Cause, action, downtime, root cause |
| Part issue | `PartIssue` | Quantity, unit cost, total cost |

### Features at a Glance

| ID | Feature | Module | Domain service | Tests |
| :--- | :--- | :--- | :--- | :--- |
| **F-01** | Breakdown request | `intake/request.py` | `IntakeService.create_request` | `test_request.py` |
| **F-02** | Priority matrix | `intake/priority.py` | `IntakeService.calculate_priority`, `calculate_due_by`, `change_priority` | `test_priority.py` |
| **F-03** | Work order lifecycle | `workorders/lifecycle.py` | `WorkOrderService.assign`, `start`, `request_parts`, `resume`, `complete`, `close` | `test_lifecycle.py` |
| **F-04** | Dispatch | `workorders/dispatch.py` | `WorkOrderService.dispatch` | `test_dispatch.py` |
| **F-05** | Lock-out tag-out | `workorders/lockout.py` | `WorkOrderService.confirm_lockout`, `validate_lockout` | `test_lockout.py` |
| **F-06** | Repair record and parts | `workorders/repair.py`, `workorders/parts.py` | `WorkOrderService.close_work_order`, `consume_parts` | `test_repair.py`, `test_parts.py` |
| **F-07** | Metrics | `reports/mttr.py`, `reports/repeats.py` | `ReportService.mttr`, `repeat_failures` | `test_mttr.py`, `test_repeats.py` |
| **F-08** | SLA monitoring | `sla/monitor.py` | `SlaService.monitor` | `test_sla.py` |

---

## 5. Business Rules

| Rule | Enforcement | Exception |
| :--- | :--- | :--- |
| **R-01** | Priority cannot change after closure | `PriorityChangeNotAllowed` |
| **R-02** | Response targets must exist for the chosen priority | `ResponseTargetError` |
| **R-03** | Dispatch requires a qualified technician in the same zone | `NoTechnicianError` |
| **R-04** | Energy assets require lock-out confirmation before start | `LockoutRequiredError` |
| **R-05** | Closure requires a matching repair record | `RepairRecordError` |
| **R-06** | Repair records require cause, action, downtime, and root cause for P1/P2 | `RepairRecordError` |
| **R-07** | Repeat failures are detected within a 30-day window | Reporting result, no exception |

All custom exceptions inherit from `MaintenanceError`, which inherits from `ValueError`.

---

## 6. Test Scenarios (T-01 to T-08)

| Scenario | What it proves | Tests | Demo section |
| :--- | :--- | :--- | :--- |
| **T-01** | Priority matrix and due-by targets | `tests/test_priority.py` | T-01 |
| **T-02** | Dispatch by skill, shift, zone, and load | `tests/test_dispatch.py` | T-02 |
| **T-03** | Work cannot start without lock-out confirmation | `tests/test_lockout.py` | T-03 |
| **T-04** | Closure is rejected without a matching repair record | `tests/test_lifecycle.py`, `tests/test_repair.py` | T-04 |
| **T-05** | MTTR average, period filtering, and asset scope | `tests/test_mttr.py` | T-05 |
| **T-06** | Repeat failure detected within 30 days | `tests/test_repeats.py` | T-06 |
| **T-07** | P1/P2 response notifications | `tests/test_sla.py` | T-07 |
| **T-08** | Parts stock consumption and cost charged to the work order | `tests/test_parts.py`, `tests/test_repair.py` | T-08 |

---

## 7. Getting Started

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate the seeded dataset
python scripts/seed.py

# 3. Run the end-to-end demo
python cli.py

# 4. Run the test suite
python -m pytest tests/ -q
```

The demo is offline and deterministic. It runs the T scenarios in workflow order: T-01, T-02, T-03, T-08, T-04, T-05, T-06, T-07.

### Seed data

`scripts/seed.py` exposes lazy generators:

* `generate_assets()`
* `generate_technicians()`
* `generate_parts()`

`seed_data(seed=42)` materialises them into 40 assets, 12 technicians, and 10 stock parts. The same seed always produces the same dataset.

### Public API practice

`api/client.py` demonstrates a `requests` call with an explicit timeout. It calls JSONPlaceholder and returns parsed JSON.

```bash
python api/client.py
```

This is the only command that uses the network. The test suite mocks `requests.get`, so tests remain offline.

### Decorators

`decorators.py` provides:

* `@logged` — logs function entry and return at INFO.
* `@timed` — logs elapsed time at DEBUG.

Both preserve function metadata with `functools.wraps` and are applied to the priority, dispatch, MTTR, repeat-failure, and SLA functions.


