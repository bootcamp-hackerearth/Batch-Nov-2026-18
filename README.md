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
│   └── priority.py      # F-02, R-01: Priority matrix calculation
├── workorders/
│   ├── lifecycle.py     # F-03: Work order state transitions & lifecycle
│   ├── dispatch.py      # F-04, R-03: Technician dispatch by skill & location
│   ├── lockout.py       # F-05, R-04: Lock-out/tag-out (LOTO) safety confirmation
│   ├── repair.py        # F-06, R-05, R-06: Repair record, root cause & closure validation
│   └── parts.py         # Spare parts stock consumption
├── reports/
│   ├── mttr.py          # F-07: Mean Time to Repair calculations
│   └── repeats.py       # F-07, R-07: Repeat failure detection (30-day window)
├── sla/
│   └── monitor.py       # F-08: SLA response target monitoring
├── api/                 # Application endpoints / interface layer
├── tests/               # T-01 to T-08: Automated test suite (priority, LOTO, lifecycle, metrics)
└── scripts/
    └── seed.py          # Seed data generator (40 assets, 12 technicians, seed=42)
```

### Features at a Glance

| ID | Feature | Module |
| :--- | :--- | :--- |
| **F-01** | Breakdown request | `intake/request.py` |
| **F-02** | Priority matrix | `intake/priority.py` |
| **F-03** | Work order lifecycle | `workorders/lifecycle.py` |
| **F-04** | Dispatch | `workorders/dispatch.py` |
| **F-05** | Lock-out tag-out (LOTO) | `workorders/lockout.py` |
| **F-06** | Repair record | `workorders/repair.py` |
| **F-07** | Metrics (MTTR & repeat failures) | `reports/mttr.py`, `reports/repeats.py` |
| **F-08** | SLA monitoring | `sla/monitor.py` |

---

## 5. Learning Outcomes & Design Questions

### What You Will Learn
* Set priority from a defined matrix of safety impact and production impact.
* Manage the work order lifecycle with dispatch and spare parts consumption.
* Report mean time to repair and detect repeat failures from history.

### Key Design Questions (Answer Before Implementation)
1. **Priority Governance:** How will priority be set, and who can change it?
2. **Closure Validation:** What must a repair record contain before it can be closed?
3. **Repeat Failure Detection:** How will repeat failures be found, and over what period?

---

## 6. Deliverables & Assessment Rubric

### Deliverables
* Breakdown intake with priority matrix
* Work order lifecycle and dispatch
* Repair history and asset records
* Mean time to repair and repeat failure report
* Tests for priority and lock-out checks

### Assessment Rubric

| Criterion | Weight | Strong Evidence Looks Like |
| :--- | :---: | :--- |
| **Workflow correctness** | 25% | Work orders move through the lifecycle only in allowed ways |
| **Priority logic** | 20% | Priority follows the matrix in every tested case |
| **History completeness** | 25% | Closed work orders cannot be missing cause, action, or downtime |
| **Metrics and reporting** | 15% | Mean time to repair and repeat failure figures match the test data |
| **Safety controls** | 15% | A lock-out confirmation is required before work starts on equipment |

---

## 7. Getting Started

```bash
# 1. Seed initial dataset (40 assets, 12 technicians, seed 42)
python scripts/seed.py

# 2. Run test suite (T-01 to T-08)
pytest tests/
```

---

## 8. Document Approval

| Role | Name | Signature | Date |
| :--- | :--- | :--- | :--- |
| **Business owner** | | | |
| **Technical lead** | | | |
| **Domain reviewer** | | | |
| **Quality / compliance reviewer** | | | |