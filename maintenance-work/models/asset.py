from sqlalchemy import Column, String, JSON, CheckConstraint
from .base import Base


class Asset(Base):
    __tablename__ = "asset"

    asset_id = Column(String(50), primary_key=True)
    zone = Column(String(50), nullable=False)
    criticality = Column(String(1), nullable=False)
    energy_types = Column(JSON, nullable=False)
    cause_codes = Column(JSON, nullable=False)

    asset_class = Column(
        String(50),
        nullable=False,
        server_default="General"
    )

    __table_args__ = (
        CheckConstraint(
            "criticality IN ('A','B','C')",
            name="check_asset_criticality"
        ),
    )