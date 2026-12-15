import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, DateTime, ForeignKey, CheckConstraint

from .base import Base


class BreakdownRequest(Base):
    __tablename__ = "breakdown_request"

    request_id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    asset_id = Column(
        String(50),
        ForeignKey("asset.asset_id"),
        nullable=False
    )

    reported_by = Column(String(100), nullable=False)
    symptom = Column(String(500), nullable=False)
    safety_impact = Column(String(20), nullable=False)
    production_impact = Column(String(20), nullable=False)
    priority = Column(String(2), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        CheckConstraint(
            "safety_impact IN ('none','minor','major')",
            name="check_safety_impact"
        ),
        CheckConstraint(
            "production_impact IN ('none','partial','line_down')",
            name="check_production_impact"
        ),
        CheckConstraint(
            "priority IN ('P1','P2','P3','P4')",
            name="check_breakdown_priority"
        ),
    )