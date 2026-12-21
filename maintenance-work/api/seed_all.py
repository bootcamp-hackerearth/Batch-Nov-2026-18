from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional, cast

from intake.priority import calculate_due_by, calculate_priority

from .app import create_app
from .database import db
from .models import (
    Asset,
    BreakdownRequest,
    PartIssue,
    RepairRecord,
    Technician,
    WorkOrder,
)


def _utc_now() -> datetime:
  return datetime.now(timezone.utc)


SEED_ASSETS: List[Dict[str, Any]] = [
    {
        "asset_id": "AST-HYD-1",
        "name": "Hydraulic Press A",
        "asset_class": "hydraulic",
        "zone": "Z1",
        "criticality": "A",
        "energy_types": ["hydraulic"],
        "cause_codes": ["SEAL_LEAK", "VALVE_FAULT"],
    },
    {
        "asset_id": "AST-MECH-1",
        "name": "Mechanical Stamping B",
        "asset_class": "mechanical",
        "zone": "Z1",
        "criticality": "B",
        "energy_types": ["mechanical"],
        "cause_codes": ["BEARING_WEAR", "MISALIGNMENT"],
    },
    {
        "asset_id": "AST-ELEC-1",
        "name": "Electrical Drive C",
        "asset_class": "electrical",
        "zone": "Z2",
        "criticality": "B",
        "energy_types": ["electrical"],
        "cause_codes": ["DRIVE_TRIP", "SENSOR_FAULT"],
    },
    {
        "asset_id": "AST-NONE-1",
        "name": "Unpowered Conveyor D",
        "asset_class": "mechanical",
        "zone": "Z2",
        "criticality": "C",
        "energy_types": [],
        "cause_codes": ["BELT_SLIP"],
    },
]

SEED_TECHNICIANS: List[Dict[str, Any]] = [
    {
        "tech_id": "TECH-HYD-A",
        "name": "Arun Nair",
        "skills": ["hydraulic"],
        "zone": "Z1",
        "shift": "A",
        "on_call": False,
    },
    {
        "tech_id": "TECH-MECH-A",
        "name": "Meera Menon",
        "skills": ["mechanical"],
        "zone": "Z1",
        "shift": "A",
        "on_call": False,
    },
    {
        "tech_id": "TECH-ELEC-B",
        "name": "Rohan Das",
        "skills": ["electrical"],
        "zone": "Z2",
        "shift": "B",
        "on_call": True,
    },
]

SEED_WORK_ORDERS: List[Dict[str, Any]] = [
    {
        "request_id": "REQ-SEED-01",
        "wo_id": "WO-SEED-01",
        "asset_id": "AST-HYD-1",
        "technician_id": "TECH-HYD-A",
        "reported_by": "OP-01",
        "symptom": "Oil seepage near main cylinder seal",
        "safety_impact": "minor",
        "production_impact": "partial",
        "skill_required": "hydraulic",
        "status": "closed",
        "days_ago": 12,
        "downtime_min": 45,
        "cause_code": "SEAL_LEAK",
        "action_taken": "Replaced piston seal kit",
        "root_cause_text": "Thermal fatigue on seal lip",
        "closed_by": "SUP-01",
        "lock_number": "LOTO-101",
        "parts": [
            {"part_no": "SEAL-HYD-01", "qty": 1, "unit_cost": "45.00"},
        ],
    },
    {
        "request_id": "REQ-SEED-02",
        "wo_id": "WO-SEED-02",
        "asset_id": "AST-HYD-1",
        "technician_id": "TECH-HYD-A",
        "reported_by": "OP-02",
        "symptom": "Repeat hydraulic seal leak under load",
        "safety_impact": "minor",
        "production_impact": "partial",
        "skill_required": "hydraulic",
        "status": "closed",
        "days_ago": 3,
        "downtime_min": 75,
        "cause_code": "SEAL_LEAK",
        "action_taken": "Re-torqued manifold and installed OEM seal",
        "root_cause_text": "Pressure spike during stroke reversal",
        "closed_by": "SUP-01",
        "lock_number": "LOTO-102",
        "parts": [
            {"part_no": "SEAL-HYD-01", "qty": 2, "unit_cost": "45.00"},
            {"part_no": "ORING-04", "qty": 4, "unit_cost": "5.50"},
        ],
    },
    {
        "request_id": "REQ-SEED-03",
        "wo_id": "WO-SEED-03",
        "asset_id": "AST-MECH-1",
        "technician_id": None,
        "reported_by": "OP-03",
        "symptom": "Bearing rattle on stamping flywheel",
        "safety_impact": "none",
        "production_impact": "none",
        "skill_required": "mechanical",
        "status": "new",
        "days_ago": 1,
        "downtime_min": 0,
        "cause_code": None,
        "action_taken": None,
        "root_cause_text": None,
        "closed_by": None,
        "lock_number": None,
        "parts": [],
    },
]


def seed_all() -> None:
  app = create_app()
  with app.app_context():
    db.create_all()

    for asset_data in SEED_ASSETS:
      asset_id = str(asset_data["asset_id"])
      if db.session.get(Asset, asset_id) is None:
        db.session.add(
            Asset(
                asset_id=asset_id,
                name=str(asset_data["name"]),
                asset_class=str(asset_data["asset_class"]),
                zone=str(asset_data["zone"]),
                criticality=str(asset_data["criticality"]),
                energy_types=list(cast(List[str], asset_data["energy_types"])),
                cause_codes=list(cast(List[str], asset_data["cause_codes"])),
            )
        )

    for tech_data in SEED_TECHNICIANS:
      tech_id = str(tech_data["tech_id"])
      if db.session.get(Technician, tech_id) is None:
        db.session.add(
            Technician(
                tech_id=tech_id,
                name=str(tech_data["name"]),
                skills=list(cast(List[str], tech_data["skills"])),
                zone=str(tech_data["zone"]),
                shift=str(tech_data["shift"]),
                on_call=bool(tech_data["on_call"]),
            )
        )

    db.session.flush()

    now = _utc_now()
    for row in SEED_WORK_ORDERS:
      request_id = str(row["request_id"])
      wo_id = str(row["wo_id"])
      asset_id = str(row["asset_id"])
      asset = db.session.get(Asset, asset_id)
      criticality = asset.criticality if asset else "C"

      days_ago = int(cast(int, row["days_ago"]))
      created_at = now - timedelta(days=days_ago)
      safety_impact = str(row["safety_impact"])
      production_impact = str(row["production_impact"])
      priority = calculate_priority(safety_impact, production_impact, criticality)
      due_by = calculate_due_by(priority, created_at)

      if db.session.get(BreakdownRequest, request_id) is None:
        db.session.add(
            BreakdownRequest(
                request_id=request_id,
                asset_id=asset_id,
                reported_by=str(row["reported_by"]),
                symptom=str(row["symptom"]),
                safety_impact=safety_impact,
                production_impact=production_impact,
                priority=priority,
                created_at=created_at,
            )
        )

      status = str(row["status"])
      downtime_min = int(cast(int, row["downtime_min"]))
      started_at: Optional[datetime] = None
      completed_at: Optional[datetime] = None
      closed_at: Optional[datetime] = None

      if status == "closed":
        started_at = created_at + timedelta(minutes=15)
        completed_at = started_at + timedelta(minutes=downtime_min)
        closed_at = completed_at + timedelta(minutes=10)

      wo = db.session.get(WorkOrder, wo_id)
      if wo is None:
        lock_number = row.get("lock_number")
        wo = WorkOrder(
            wo_id=wo_id,
            request_id=request_id,
            asset_id=asset_id,
            technician_id=cast(Optional[str], row.get("technician_id")),
            status=status,
            skill_required=str(row["skill_required"]),
            lock_out_confirmed=bool(lock_number),
            lock_number=str(lock_number) if lock_number else None,
            due_by=due_by,
            started_at=started_at,
            completed_at=completed_at,
            closed_at=closed_at,
            created_at=created_at,
        )
        db.session.add(wo)

      existing_parts = PartIssue.query.filter_by(wo_id=wo_id).count()
      if existing_parts == 0:
        parts = cast(List[Dict[str, Any]], row.get("parts") or [])
        for part_item in parts:
          part_no = str(part_item["part_no"])
          qty = int(cast(int, part_item["qty"]))
          unit_cost = Decimal(str(part_item["unit_cost"]))
          db.session.add(
              PartIssue(
                  wo_id=wo_id,
                  part_no=part_no,
                  qty=qty,
                  unit_cost=unit_cost,
              )
          )

      cause_code = row.get("cause_code")
      if status == "closed" and cause_code:
        existing_repair = RepairRecord.query.filter_by(wo_id=wo_id).first()
        if existing_repair is None:
          db.session.add(
              RepairRecord(
                  wo_id=wo_id,
                  cause_code=str(cause_code),
                  action_taken=str(row.get("action_taken") or "Completed"),
                  downtime_min=downtime_min,
                  root_cause_text=cast(Optional[str], row.get("root_cause_text")),
                  closed_by=str(row.get("closed_by") or "SUP-01"),
                  closed_at=closed_at or now,
              )
          )

    db.session.commit()
    print("Seed completed successfully.")


if __name__ == "__main__":
  seed_all()