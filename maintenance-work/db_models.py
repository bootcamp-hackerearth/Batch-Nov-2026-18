"""S2-T03 (W4D1): SQLAlchemy ORM models for 'asset' and 'breakdown_request'."""

from datetime import datetime, timezone
from typing import Any
import uuid

from sqlalchemy import CHAR, JSON, CheckConstraint, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base


class AssetModel(Base):
    """Manufacturing machine/equipment persisted in MySQL (TDD Section 13)."""

    __tablename__ = 'asset'
    __table_args__ = (
        CheckConstraint("criticality IN ('A', 'B', 'C')", name='chk_asset_criticality'),
    )

    asset_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    zone: Mapped[str] = mapped_column(String(64), nullable=False)
    criticality: Mapped[str] = mapped_column(CHAR(1), nullable=False)
    asset_class: Mapped[str] = mapped_column(String(64), nullable=False, default='general')
    energy_types: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    cause_codes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    breakdown_requests: Mapped[list['BreakdownRequestModel']] = relationship(
        back_populates='asset',
        passive_deletes=True,
    )

    def to_dict(self) -> dict[str, Any]:
        return {
            'asset_id': self.asset_id,
            'zone': self.zone,
            'criticality': self.criticality,
            'asset_class': self.asset_class,
            'energy_types': self.energy_types,
            'cause_codes': self.cause_codes,
        }


class BreakdownRequestModel(Base):
    """Operator breakdown report stored in MySQL (TDD Section 13)."""

    __tablename__ = 'breakdown_request'
    __table_args__ = (
        CheckConstraint("safety_impact IN ('none', 'minor', 'major')", name='chk_req_safety_impact'),
        CheckConstraint("production_impact IN ('none', 'partial', 'line_down')", name='chk_req_production_impact'),
        CheckConstraint("priority IN ('P1', 'P2', 'P3', 'P4')", name='chk_req_priority'),
    )

    request_id: Mapped[str] = mapped_column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey('asset.asset_id', ondelete='RESTRICT'),
        nullable=False,
        index=True,
    )
    reported_by: Mapped[str] = mapped_column(String(120), nullable=False)
    symptom: Mapped[str] = mapped_column(String(500), nullable=False)
    safety_impact: Mapped[str] = mapped_column(String(16), nullable=False)
    production_impact: Mapped[str] = mapped_column(String(16), nullable=False)
    priority: Mapped[str] = mapped_column(String(4), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    asset: Mapped['AssetModel'] = relationship(back_populates='breakdown_requests')

    def to_dict(self) -> dict[str, Any]:
        return {
            'request_id': self.request_id,
            'asset_id': self.asset_id,
            'reported_by': self.reported_by,
            'symptom': self.symptom,
            'safety_impact': self.safety_impact,
            'production_impact': self.production_impact,
            'priority': self.priority,
            'created_at': self.created_at.isoformat(),
        }
