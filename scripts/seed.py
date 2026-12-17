import argparse
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import os
import sys

# Ensure project root is on sys.path when running `python scripts/seed.py`
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
  sys.path.insert(0, PROJECT_ROOT)

from app import create_app
from app.extensions import db
from app.models import (
    Asset,
    BreakdownRequest,
    PartIssue,
    RepairRecord,
    Technician,
    WorkOrder,
)


def reset_tables() -> None:
  """Delete rows in child-to-parent order to respect foreign keys."""
  db.session.query(PartIssue).delete()
  db.session.query(RepairRecord).delete()
  db.session.query(WorkOrder).delete()
  db.session.query(BreakdownRequest).delete()
  db.session.query(Technician).delete()
  db.session.query(Asset).delete()
  db.session.commit()


def build_assets() -> list:
  """Build 40 deterministic assets including AST-PM-01 for the Postman collection."""
  classes = ["hydraulic", "mechanical", "electrical"]
  zones = ["Z1", "Z2", "Z3"]
  criticalities = ["A", "B", "C"]
  cause_pool = {
      "hydraulic": ["SEAL_LEAK", "VALVE_FAULT", "PRESSURE_DROP"],
      "mechanical": ["BEARING_WEAR", "MISALIGNMENT", "BELT_SLIP"],
      "electrical": ["DRIVE_TRIP", "SENSOR_FAULT", "OVERHEAT"],
  }

  assets = [
      {
          "asset_id": "AST-PM-01",
          "name": "Hydraulic Press 1",
          "asset_class": "hydraulic",
          "zone": "Z1",
          "criticality": "A",
          "energy_types": ["hydraulic"],
          "cause_codes": ["SEAL_LEAK", "VALVE_FAULT", "PRESSURE_DROP"],
      }
  ]

  for idx in range(2, 41):
    asset_class = classes[(idx - 2) % len(classes)]
    zone = zones[(idx - 2) % len(zones)]
    criticality = criticalities[(idx - 2) % len(criticalities)]
    energy_types = [] if idx % 7 == 0 else [asset_class]
    assets.append({
        "asset_id": f"AST-{idx:03d}",
        "name": f"{asset_class.title()} Unit {idx:02d}",
        "asset_class": asset_class,
        "zone": zone,
        "criticality": criticality,
        "energy_types": energy_types,
        "cause_codes": cause_pool[asset_class],
    })

  return assets


def build_technicians() -> list:
  """Build 12 technicians including TECH-HYD-01 for the Postman collection."""
  shifts = ["A", "B", "C"]
  zones = ["Z1", "Z2", "Z3"]
  skill_sets = [
      ["hydraulic", "mechanical"],
      ["mechanical"],
      ["electrical"],
      ["hydraulic", "electrical"],
  ]

  techs = [
      {
          "tech_id": "TECH-HYD-01",
          "skills": ["hydraulic", "mechanical"],
          "zone": "Z1",
          "shift": "A",
          "on_call": False,
      }
  ]

  for idx in range(2, 13):
    techs.append({
        "tech_id": f"TECH-{idx:03d}",
        "skills": skill_sets[(idx - 2) % len(skill_sets)],
        "zone": zones[(idx - 2) % len(zones)],
        "shift": shifts[(idx - 2) % len(shifts)],
        "on_call": idx % 3 == 0,
    })

  return techs


def upsert_assets() -> None:
  for data in build_assets():
    existing = db.session.get(Asset, data["asset_id"])
    if existing:
      existing.name = data["name"]
      existing.asset_class = data["asset_class"]
      existing.zone = data["zone"]
      existing.criticality = data["criticality"]
      existing.energy_types = data["energy_types"]
      existing.cause_codes = data["cause_codes"]
    else:
      db.session.add(Asset(**data))
  db.session.commit()


def upsert_technicians() -> None:
  for data in build_technicians():
    existing = db.session.get(Technician, data["tech_id"])
    if existing:
      existing.skills = data["skills"]
      existing.zone = data["zone"]
      existing.shift = data["shift"]
      existing.on_call = data["on_call"]
    else:
      db.session.add(Technician(**data))
  db.session.commit()


def upsert_historical_records() -> None:
  """Seed closed breakdown/WO/repair records for MTTR & repeat-failure reports."""
  now = datetime.now(timezone.utc)

  records = [
      {
          "req_id": "REQ-SEED-01",
          "wo_id": "WO-SEED-01",
          "asset_id": "AST-002",
          "tech_id": "TECH-002",
          "reported_by": "OP-01",
          "symptom": "Abnormal bearing vibration on main drive",
          "safety_impact": "none",
          "production_impact": "partial",
          "priority": "P2",
          "days_ago": 18,
          "downtime_min": 45,
          "cause_code": "BEARING_WEAR",
          "action_taken": "Replaced drive bearing and re-aligned shaft",
          "root_cause_text": "Insufficient lubrication interval",
          "closed_by": "SUP-01",
          "part": ("BRG-6205", 1, Decimal("28.50")),
      },
      {
          "req_id": "REQ-SEED-02",
          "wo_id": "WO-SEED-02",
          "asset_id": "AST-002",
          "tech_id": "TECH-002",
          "reported_by": "OP-02",
          "symptom": "Repeat bearing heat rise during shift A",
          "safety_impact": "none",
          "production_impact": "none",
          "priority": "P3",
          "days_ago": 7,
          "downtime_min": 75,
          "cause_code": "BEARING_WEAR",
          "action_taken": "Installed high-temp bearing and checked housing",
          "root_cause_text": None,
          "closed_by": "SUP-01",
          "part": ("BRG-6205-HT", 1, Decimal("34.00")),
      },
  ]

  for item in records:
    ts = now - timedelta(days=item["days_ago"])

    req = db.session.get(BreakdownRequest, item["req_id"])
    if not req:
      req = BreakdownRequest(
          request_id=item["req_id"],
          asset_id=item["asset_id"],
          reported_by=item["reported_by"],
          symptom=item["symptom"],
          safety_impact=item["safety_impact"],
          production_impact=item["production_impact"],
          priority=item["priority"],
          created_at=ts,
      )
      db.session.add(req)
      db.session.flush()

    wo = db.session.get(WorkOrder, item["wo_id"])
    if not wo:
      wo = WorkOrder(
          wo_id=item["wo_id"],
          request_id=req.request_id,
          asset_id=item["asset_id"],
          status="closed",
          skill_required="mechanical",
          technician_id=item["tech_id"],
          lock_out_confirmed=True,
          lock_number=f"LOTO-{item['wo_id']}",
          due_by=ts + timedelta(hours=2),
          started_at=ts + timedelta(minutes=10),
          completed_at=ts + timedelta(minutes=item["downtime_min"]),
          closed_at=ts + timedelta(minutes=item["downtime_min"] + 5),
          created_at=ts,
      )
      db.session.add(wo)
      db.session.flush()

    existing_rr = RepairRecord.query.filter_by(wo_id=wo.wo_id).first()
    if not existing_rr:
      rr = RepairRecord(
          wo_id=wo.wo_id,
          cause_code=item["cause_code"],
          action_taken=item["action_taken"],
          downtime_min=item["downtime_min"],
          root_cause_text=item["root_cause_text"],
          closed_by=item["closed_by"],
      )
      db.session.add(rr)

    part_no, qty, unit_cost = item["part"]
    existing_part = PartIssue.query.filter_by(
        wo_id=wo.wo_id, part_no=part_no
    ).first()
    if not existing_part:
      db.session.add(
          PartIssue(
              wo_id=wo.wo_id,
              part_no=part_no,
              qty=qty,
              unit_cost=unit_cost,
          )
      )

  db.session.commit()


def run_seed(reset: bool = False, env_name: str = "development") -> None:
  flask_app = create_app(env_name)
  with flask_app.app_context():
    if reset:
      reset_tables()
    upsert_assets()
    upsert_technicians()
    upsert_historical_records()
    print(
        f"Seed complete ({env_name}): "
        f"{Asset.query.count()} assets, "
        f"{Technician.query.count()} technicians, "
        f"{BreakdownRequest.query.count()} breakdowns, "
        f"{WorkOrder.query.count()} work orders, "
        f"{RepairRecord.query.count()} repair records."
    )


def main() -> None:
  parser = argparse.ArgumentParser(
      description="Seed MFG-CP-06 database tables."
  )
  parser.add_argument(
      "--reset",
      action="store_true",
      help="Clear existing rows before seeding.",
  )
  parser.add_argument(
      "--env",
      default="development",
      choices=["development", "production", "testing", "test"],
      help="Flask config environment to target (default: development -> mfg_cp06_db).",
  )
  args = parser.parse_args()
  run_seed(reset=args.reset, env_name=args.env)


if __name__ == "__main__":
  main()