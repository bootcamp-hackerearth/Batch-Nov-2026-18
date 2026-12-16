from sqlalchemy.dialects.mysql import CHAR
from api.db import db


class PartIssue(db.Model):
    __tablename__ = "part_issue"
    __table_args__ = (
        db.CheckConstraint("qty >= 1", name="ck_part_issue_qty"),
    )

    id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    wo_id = db.Column(CHAR(36), db.ForeignKey("work_order.wo_id"), nullable=False)
    part_no = db.Column(db.String(64), nullable=False)
    qty = db.Column(db.Integer, nullable=False)
    unit_cost = db.Column(db.Numeric(12, 2), nullable=False)

    work_order = db.relationship("WorkOrder", back_populates="part_issues")
