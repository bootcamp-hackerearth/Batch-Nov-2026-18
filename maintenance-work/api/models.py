from datetime import datetime, timezone
import uuid
from .extensions import db


def _uuid_str() -> str:
  return str(uuid.uuid4())


def _utcnow() -> datetime:
  return datetime.now(timezone.utc)


class Asset(db.Model):
  __tablename__ = "asset"

  asset_id = db.Column(db.String(36), primary_key=True, default=_uuid_str)
  name = db.Column(db.String(120), nullable=False)
  asset_class = db.Column(db.String(50), nullable=False)
  zone = db.Column(db.String(50), nullable=False)
  criticality = db.Column(db.String(1), nullable=False)
  energy_types = db.Column(db.JSON, nullable=False, default=list)
  cause_codes = db.Column(db.JSON, nullable=False, default=list)
  created_at = db.Column(
      db.DateTime(timezone=True), nullable=False, default=_utcnow
  )


class Technician(db.Model):
  __tablename__ = "technician"

  tech_id = db.Column(db.String(36), primary_key=True, default=_uuid_str)
  skills = db.Column(db.JSON, nullable=False, default=list)
  zone = db.Column(db.String(50), nullable=False)
  shift = db.Column(db.String(1), nullable=False)
  on_call = db.Column(db.Boolean, nullable=False, default=False)


class BreakdownRequest(db.Model):
  __tablename__ = "breakdown_request"

  request_id = db.Column(db.String(36), primary_key=True, default=_uuid_str)
  asset_id = db.Column(
      db.String(36), db.ForeignKey("asset.asset_id"), nullable=False
  )
  reported_by = db.Column(db.String(100), nullable=False)
  symptom = db.Column(db.String(500), nullable=False)
  safety_impact = db.Column(db.String(20), nullable=False)
  production_impact = db.Column(db.String(20), nullable=False)
  priority = db.Column(db.String(2), nullable=False)
  created_at = db.Column(
      db.DateTime(timezone=True), nullable=False, default=_utcnow
  )


class WorkOrder(db.Model):
  __tablename__ = "work_order"

  wo_id = db.Column(db.String(36), primary_key=True, default=_uuid_str)
  request_id = db.Column(
      db.String(36),
      db.ForeignKey("breakdown_request.request_id"),
      nullable=False,
  )
  asset_id = db.Column(
      db.String(36), db.ForeignKey("asset.asset_id"), nullable=False
  )
  status = db.Column(db.String(20), nullable=False, default="new")
  skill_required = db.Column(db.String(50), nullable=False)
  technician_id = db.Column(
      db.String(36), db.ForeignKey("technician.tech_id"), nullable=True
  )
  lock_out_confirmed = db.Column(db.Boolean, nullable=False, default=False)
  lock_number = db.Column(db.String(50), nullable=True)
  due_by = db.Column(db.DateTime(timezone=True), nullable=False)
  started_at = db.Column(db.DateTime(timezone=True), nullable=True)
  completed_at = db.Column(db.DateTime(timezone=True), nullable=True)
  closed_at = db.Column(db.DateTime(timezone=True), nullable=True)
  created_at = db.Column(
      db.DateTime(timezone=True), nullable=False, default=_utcnow
  )


class RepairRecord(db.Model):
  __tablename__ = "repair_record"

  wo_id = db.Column(
      db.String(36), db.ForeignKey("work_order.wo_id"), primary_key=True
  )
  cause_code = db.Column(db.String(50), nullable=False)
  action_taken = db.Column(db.Text, nullable=False)
  downtime_min = db.Column(db.Integer, nullable=False)
  root_cause_text = db.Column(db.Text, nullable=True)
  closed_by = db.Column(db.String(100), nullable=False)


class PartIssue(db.Model):
  __tablename__ = "part_issue"

  id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
  wo_id = db.Column(
      db.String(36), db.ForeignKey("work_order.wo_id"), nullable=False
  )
  part_no = db.Column(db.String(50), nullable=False)
  qty = db.Column(db.Integer, nullable=False)
  unit_cost = db.Column(db.Numeric(12, 2), nullable=False, default=0)
  issued_at = db.Column(
      db.DateTime(timezone=True), nullable=False, default=_utcnow
  )