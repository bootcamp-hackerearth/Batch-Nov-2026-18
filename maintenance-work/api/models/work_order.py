import uuid
from sqlalchemy.dialects.mysql import CHAR
from api.db import db


class WorkOrder(db.Model):
    __tablename__ = "work_order"
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('new', 'assigned', 'in_progress', 'waiting_parts', 'completed', 'closed')",
            name="ck_work_order_status",
        ),
    )

    wo_id = db.Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    request_id = db.Column(CHAR(36), db.ForeignKey("breakdown_request.request_id"), nullable=False)
    asset_id = db.Column(db.String(64), db.ForeignKey("asset.asset_id"), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="new")
    skill_required = db.Column(db.String(32), nullable=False)
    technician_id = db.Column(db.String(64), db.ForeignKey("technician.tech_id"))
    lock_out_confirmed = db.Column(db.Boolean, nullable=False, default=False)
    lock_number = db.Column(db.String(64))
    action_taken = db.Column(db.Text)
    due_by = db.Column(db.DateTime, nullable=False)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    closed_at = db.Column(db.DateTime)

    request = db.relationship("BreakdownRequest", back_populates="work_order")
    asset = db.relationship("Asset", back_populates="work_orders")
    technician = db.relationship("Technician", back_populates="work_orders")
    repair_record = db.relationship("RepairRecord", back_populates="work_order", uselist=False)
    part_issues = db.relationship("PartIssue", back_populates="work_order")
