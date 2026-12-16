import uuid
from datetime import datetime, timezone
from sqlalchemy.dialects.mysql import CHAR
from api.db import db


class BreakdownRequest(db.Model):
    __tablename__ = "breakdown_request"
    __table_args__ = (
        db.CheckConstraint("safety_impact IN ('none', 'minor', 'major')", name="ck_breakdown_safety_impact"),
        db.CheckConstraint("production_impact IN ('none', 'partial', 'line_down')", name="ck_breakdown_production_impact"),
        db.CheckConstraint("priority IN ('P1', 'P2', 'P3', 'P4')", name="ck_breakdown_priority"),
    )

    request_id = db.Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id = db.Column(db.String(64), db.ForeignKey("asset.asset_id"), nullable=False)
    reported_by = db.Column(db.String(128), nullable=False)
    symptom = db.Column(db.String(500), nullable=False)
    safety_impact = db.Column(db.String(16), nullable=False)
    production_impact = db.Column(db.String(16), nullable=False)
    priority = db.Column(db.String(2), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    asset = db.relationship("Asset", back_populates="breakdown_requests")
    work_order = db.relationship("WorkOrder", back_populates="request", uselist=False)
