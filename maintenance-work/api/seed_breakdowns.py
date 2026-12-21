from datetime import datetime, timedelta, timezone
from decimal import Decimal
from .database import db
from .models import BreakdownRequest, PartIssue, RepairRecord, WorkOrder


def seed_breakdowns() -> int:
  now = datetime.now(timezone.utc)
  ts = now - timedelta(days=7)
  req_id, wo_id = "REQ-SEED-02", "WO-SEED-02"
  asset_id, tech_id = "AST-MECH-1", "TECH-MECH-A"
  if not db.session.get(BreakdownRequest, req_id):
    db.session.add(
        BreakdownRequest(
            request_id=req_id,
            asset_id=asset_id,
            reported_by="OP-02",
            symptom="Repeat bearing heat rise during shift A",
            safety_impact="none",
            production_impact="none",
            priority="P3",
            created_at=ts,
        )
    )
    db.session.flush()
  if not db.session.get(WorkOrder, wo_id):
    db.session.add(
        WorkOrder(
            wo_id=wo_id,
            request_id=req_id,
            asset_id=asset_id,
            status="closed",
            skill_required="mechanical",
            technician_id=tech_id,
            lock_out_confirmed=True,
            lock_number="LOTO-WO-SEED-02",
            due_by=ts + timedelta(hours=8),
            started_at=ts + timedelta(minutes=10),
            completed_at=ts + timedelta(minutes=75),
            closed_at=ts + timedelta(minutes=80),
            created_at=ts,
        )
    )
    db.session.flush()
  if not RepairRecord.query.filter_by(wo_id=wo_id).first():
    db.session.add(
        RepairRecord(
            wo_id=wo_id,
            cause_code="BEARING_WEAR",
            action_taken="Installed high-temp bearing",
            downtime_min=75,
            root_cause_text=None,
            closed_by="SUP-01",
        )
    )
  if not PartIssue.query.filter_by(wo_id=wo_id, part_no="BRG-6205-HT").first():
    db.session.add(
        PartIssue(
            wo_id=wo_id, part_no="BRG-6205-HT", qty=1, unit_cost=Decimal("34.00")
        )
    )
  db.session.commit()
  return 1