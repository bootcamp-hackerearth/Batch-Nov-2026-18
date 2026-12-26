# mypy: disable-error-code="name-defined"

import uuid
from datetime import datetime
from typing import Any

from api.database import db


class BaseModel(db.Model):
    __abstract__ = True

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)


class Asset(BaseModel):
    __tablename__ = "asset"

    asset_id = db.Column(db.String(50), primary_key=True)
    zone = db.Column(db.String(50), nullable=False)
    criticality = db.Column(db.String(1), nullable=False)
    asset_class = db.Column(db.String(50), nullable=False)
    energy_types = db.Column(db.JSON, nullable=False)
    cause_codes = db.Column(db.JSON, nullable=False)

    breakdown_requests = db.relationship("BreakdownRequest", back_populates="asset")


class BreakdownRequest(BaseModel):
    __tablename__ = "breakdown_request"

    request_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id = db.Column(db.String(50), db.ForeignKey("asset.asset_id"), nullable=False)
    reported_by = db.Column(db.String(100), nullable=False)
    symptom = db.Column(db.String(500), nullable=False)
    safety_impact = db.Column(db.String(20), nullable=False)
    production_impact = db.Column(db.String(20), nullable=False)
    priority = db.Column(db.String(2), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    asset = db.relationship("Asset", back_populates="breakdown_requests")


class Technician(BaseModel):
    __tablename__ = "technician"

    tech_id = db.Column(db.String(50), primary_key=True)
    skills = db.Column(db.JSON, nullable=False)
    zone = db.Column(db.String(50), nullable=False)
    shift = db.Column(db.String(1), nullable=False)
    on_call = db.Column(db.Boolean, nullable=False)


class WorkOrder(BaseModel):
    __tablename__ = "work_order"

    wo_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    request_id = db.Column(db.String(36), db.ForeignKey("breakdown_request.request_id"), nullable=False)
    asset_id = db.Column(db.String(50), db.ForeignKey("asset.asset_id"), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    skill_required = db.Column(db.String(100), nullable=False)
    technician_id = db.Column(db.String(50), db.ForeignKey("technician.tech_id"), nullable=True)
    lock_out_confirmed = db.Column(db.Boolean, nullable=False, default=False)
    lock_number = db.Column(db.String(50), nullable=True)
    due_by = db.Column(db.DateTime, nullable=False)
    started_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    closed_at = db.Column(db.DateTime, nullable=True)
    action_taken = db.Column(db.Text, nullable=True)


class RepairRecord(BaseModel):
    __tablename__ = "repair_record"

    wo_id = db.Column(db.String(36), db.ForeignKey("work_order.wo_id"), primary_key=True)
    cause_code = db.Column(db.String(100), nullable=False)
    action_taken = db.Column(db.Text, nullable=False)
    downtime_min = db.Column(db.Integer, nullable=False)
    root_cause_text = db.Column(db.Text, nullable=True)
    closed_by = db.Column(db.String(100), nullable=False)


class PartIssue(BaseModel):
    __tablename__ = "part_issue"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    wo_id = db.Column(db.String(36), db.ForeignKey("work_order.wo_id"), nullable=False)
    part_no = db.Column(db.String(50), nullable=False)
    qty = db.Column(db.Integer, nullable=False)
    unit_cost = db.Column(db.Numeric(12, 2), nullable=False)


class SpareStock(BaseModel):
    __tablename__ = "spare_stock"

    part_no = db.Column(db.String(50), primary_key=True)
    quantity = db.Column(db.Integer, nullable=False)


class SupervisorNotification(BaseModel):
    __tablename__ = "supervisor_notification"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    breakdown_id = db.Column(db.String(36), nullable=False)
    work_order_id = db.Column(db.String(36), nullable=False)
    notification_type = db.Column(db.String(50), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    is_read = db.Column(db.Boolean, nullable=False, default=False)

    __table_args__ = (
        db.UniqueConstraint(
            "breakdown_id", "notification_type",
            name="uq_supervisor_notification_breakdown_type"
        ),
    )
