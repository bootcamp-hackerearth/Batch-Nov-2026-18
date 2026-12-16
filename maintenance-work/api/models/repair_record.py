from sqlalchemy.dialects.mysql import CHAR
from api.db import db


class RepairRecord(db.Model):
    __tablename__ = "repair_record"
    __table_args__ = (
        db.CheckConstraint("downtime_min >= 0", name="ck_repair_record_downtime_min"),
    )

    wo_id = db.Column(CHAR(36), db.ForeignKey("work_order.wo_id"), primary_key=True)
    cause_code = db.Column(db.String(64), nullable=False)
    action_taken = db.Column(db.Text, nullable=False)
    downtime_min = db.Column(db.Integer, nullable=False)
    root_cause_text = db.Column(db.Text)
    closed_by = db.Column(db.String(128), nullable=False)

    work_order = db.relationship("WorkOrder", back_populates="repair_record")
