from api.db import db


class Asset(db.Model):
    __tablename__ = "asset"
    __table_args__ = (
        db.CheckConstraint("criticality IN ('A', 'B', 'C')", name="ck_asset_criticality"),
    )

    asset_id = db.Column(db.String(64), primary_key=True)
    zone = db.Column(db.String(64), nullable=False)
    criticality = db.Column(db.String(1), nullable=False)
    energy_types = db.Column(db.JSON, nullable=False)
    cause_codes = db.Column(db.JSON, nullable=False)

    breakdown_requests = db.relationship("BreakdownRequest", back_populates="asset")
    work_orders = db.relationship("WorkOrder", back_populates="asset")
