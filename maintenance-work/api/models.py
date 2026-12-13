import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint, DateTime, ForeignKey, String, Text,
    Boolean, Integer, Numeric, BigInteger
)
from sqlalchemy.dialects.mysql import CHAR, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.database import Base


class Asset(Base):
    __tablename__ = "asset"

    asset_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    zone: Mapped[str] = mapped_column(String(50), nullable=False)
    criticality: Mapped[str] = mapped_column(String(1), nullable=False)
    energy_types: Mapped[list] = mapped_column(JSON, nullable=False)
    cause_codes: Mapped[list] = mapped_column(JSON, nullable=False)

    __table_args__ = (
        CheckConstraint("criticality IN ('A', 'B', 'C')"),
    )

    breakdown_requests = relationship(
        "BreakdownRequest", back_populates="asset"
    )


class BreakdownRequest(Base):
    __tablename__ = "breakdown_request"

    request_id: Mapped[str] = mapped_column(
        CHAR(36), primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    asset_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("asset.asset_id"), nullable=False
    )
    reported_by: Mapped[str] = mapped_column(String(100), nullable=False)
    symptom: Mapped[str] = mapped_column(String(500), nullable=False)
    safety_impact: Mapped[str] = mapped_column(String(20), nullable=False)
    production_impact: Mapped[str] = mapped_column(String(20), nullable=False)
    priority: Mapped[str] = mapped_column(String(2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now
    )

    __table_args__ = (
        CheckConstraint("priority IN ('P1', 'P2', 'P3', 'P4')"),
    )

    asset = relationship("Asset", back_populates="breakdown_requests")


class Technician(Base):
    __tablename__ = "technician"

    tech_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    skills: Mapped[list] = mapped_column(JSON, nullable=False)
    zone: Mapped[str] = mapped_column(String(50), nullable=False)
    shift: Mapped[str] = mapped_column(String(1), nullable=False)
    on_call: Mapped[bool] = mapped_column(Boolean, nullable=False)


class WorkOrder(Base):
    __tablename__ = "work_order"

    wo_id: Mapped[str] = mapped_column(
        CHAR(36), primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    request_id: Mapped[str] = mapped_column(
        CHAR(36), ForeignKey("breakdown_request.request_id"), nullable=False
    )
    asset_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("asset.asset_id"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    skill_required: Mapped[str] = mapped_column(String(100), nullable=False)
    technician_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    lock_out_confirmed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    lock_number: Mapped[str | None] = mapped_column(String(50), nullable=True)
    due_by: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    action_taken: Mapped[str | None] = mapped_column(Text, nullable=True)


class RepairRecord(Base):
    __tablename__ = "repair_record"

    wo_id: Mapped[str] = mapped_column(
        CHAR(36), ForeignKey("work_order.wo_id"), primary_key=True
    )
    cause_code: Mapped[str] = mapped_column(Text, nullable=False)
    action_taken: Mapped[str] = mapped_column(Text, nullable=False)
    downtime_min: Mapped[int] = mapped_column(Integer, nullable=False)
    root_cause_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    closed_by: Mapped[str] = mapped_column(Text, nullable=False)

    __table_args__ = (
        CheckConstraint("downtime_min >= 0"),
    )


class PartIssue(Base):
    __tablename__ = "part_issue"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    wo_id: Mapped[str] = mapped_column(
        CHAR(36), ForeignKey("work_order.wo_id"), nullable=False
    )
    part_no: Mapped[str] = mapped_column(Text, nullable=False)
    qty: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_cost: Mapped[float] = mapped_column(
        Numeric(12, 2), nullable=False
    )