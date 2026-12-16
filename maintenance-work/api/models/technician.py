from api.db import db


class Technician(db.Model):
    __tablename__ = "technician"
    __table_args__ = (
        db.CheckConstraint("shift IN ('A', 'B', 'C')", name="ck_technician_shift"),
    )

    tech_id = db.Column(db.String(64), primary_key=True)
    skills = db.Column(db.JSON, nullable=False)
    zone = db.Column(db.String(64), nullable=False)
    shift = db.Column(db.String(1), nullable=False)
    on_call = db.Column(db.Boolean, nullable=False, default=False)

    work_orders = db.relationship("WorkOrder", back_populates="technician")
