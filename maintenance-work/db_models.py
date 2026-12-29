"""SQLAlchemy ORM models for MFG-CP-06 tables (including spare_stock)."""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any
import uuid

from sqlalchemy import BigInteger, Boolean, CHAR, CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Integer, JSON, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base

_SQLITE_PK_BIGINT = BigInteger().with_variant(Integer, 'sqlite')


class AssetModel(Base):
    __tablename__ = 'asset'
    __table_args__ = (CheckConstraint("criticality IN ('A', 'B', 'C')", name='chk_asset_criticality'),)

    asset_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    zone: Mapped[str] = mapped_column(String(64), nullable=False)
    criticality: Mapped[str] = mapped_column(CHAR(1), nullable=False)
    asset_class: Mapped[str] = mapped_column(String(64), nullable=False, default='general')
    energy_types: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    cause_codes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    breakdown_requests: Mapped[list['BreakdownRequestModel']] = relationship(back_populates='asset')
    work_orders: Mapped[list['WorkOrderModel']] = relationship(back_populates='asset')

    def to_dict(self) -> dict[str, Any]:
        return {
            'asset_id': self.asset_id, 'zone': self.zone, 'criticality': self.criticality,
            'asset_class': self.asset_class, 'energy_types': self.energy_types, 'cause_codes': self.cause_codes,
        }


class BreakdownRequestModel(Base):
    __tablename__ = 'breakdown_request'
    __table_args__ = (
        CheckConstraint("safety_impact IN ('none', 'minor', 'major')", name='chk_req_safety_impact'),
        CheckConstraint("production_impact IN ('none', 'partial', 'line_down')", name='chk_req_production_impact'),
        CheckConstraint("priority IN ('P1', 'P2', 'P3', 'P4')", name='chk_req_priority'),
    )

    request_id: Mapped[str] = mapped_column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey('asset.asset_id', ondelete='RESTRICT'), nullable=False, index=True)
    reported_by: Mapped[str] = mapped_column(String(120), nullable=False)
    symptom: Mapped[str] = mapped_column(String(500), nullable=False)
    safety_impact: Mapped[str] = mapped_column(String(16), nullable=False)
    production_impact: Mapped[str] = mapped_column(String(16), nullable=False)
    priority: Mapped[str] = mapped_column(String(4), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    asset: Mapped['AssetModel'] = relationship(back_populates='breakdown_requests')

    def to_dict(self) -> dict[str, Any]:
        return {
            'request_id': self.request_id, 'asset_id': self.asset_id, 'reported_by': self.reported_by,
            'symptom': self.symptom, 'safety_impact': self.safety_impact,
            'production_impact': self.production_impact, 'priority': self.priority,
            'created_at': self.created_at.isoformat(),
        }


class TechnicianModel(Base):
    __tablename__ = 'technician'
    __table_args__ = (CheckConstraint("shift IN ('A', 'B', 'C')", name='chk_tech_shift'),)

    tech_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    skills: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    zone: Mapped[str] = mapped_column(String(64), nullable=False)
    shift: Mapped[str] = mapped_column(CHAR(1), nullable=False)
    on_call: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    absent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    work_orders: Mapped[list['WorkOrderModel']] = relationship(back_populates='technician')

    def to_dict(self) -> dict[str, Any]:
        return {
            'tech_id': self.tech_id, 'skills': self.skills, 'zone': self.zone,
            'shift': self.shift, 'on_call': self.on_call, 'absent': self.absent,
        }


class WorkOrderModel(Base):
    __tablename__ = 'work_order'
    __table_args__ = (
        CheckConstraint("status IN ('new', 'assigned', 'in_progress', 'waiting_parts', 'completed', 'closed')", name='chk_wo_status'),
        CheckConstraint("priority IN ('P1', 'P2', 'P3', 'P4')", name='chk_wo_priority'),
    )

    wo_id: Mapped[str] = mapped_column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    request_id: Mapped[str] = mapped_column(CHAR(36), ForeignKey('breakdown_request.request_id', ondelete='RESTRICT'), nullable=False)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey('asset.asset_id', ondelete='RESTRICT'), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default='new')
    priority: Mapped[str] = mapped_column(String(4), nullable=False, default='P4')
    skill_required: Mapped[str] = mapped_column(String(32), nullable=False)
    technician_id: Mapped[str | None] = mapped_column(String(64), ForeignKey('technician.tech_id', ondelete='SET NULL'), nullable=True, index=True)
    lock_out_confirmed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    lock_number: Mapped[str | None] = mapped_column(String(64), nullable=True)
    due_by: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    action_taken: Mapped[str | None] = mapped_column(Text, nullable=True)

    asset: Mapped['AssetModel'] = relationship(back_populates='work_orders')
    technician: Mapped['TechnicianModel | None'] = relationship(back_populates='work_orders')
    repair_record: Mapped['RepairRecordModel | None'] = relationship(back_populates='work_order', uselist=False)
    part_issues: Mapped[list['PartIssueModel']] = relationship(back_populates='work_order')

    def to_dict(self) -> dict[str, Any]:
        return {
            'wo_id': self.wo_id, 'request_id': self.request_id, 'asset_id': self.asset_id,
            'status': self.status, 'priority': self.priority, 'skill_required': self.skill_required,
            'technician_id': self.technician_id, 'lock_out_confirmed': self.lock_out_confirmed,
            'lock_number': self.lock_number, 'due_by': self.due_by.isoformat(),
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'closed_at': self.closed_at.isoformat() if self.closed_at else None,
            'action_taken': self.action_taken,
        }


class RepairRecordModel(Base):
    __tablename__ = 'repair_record'
    __table_args__ = (CheckConstraint('downtime_min >= 0', name='chk_repair_downtime'),)

    wo_id: Mapped[str] = mapped_column(CHAR(36), ForeignKey('work_order.wo_id', ondelete='RESTRICT'), primary_key=True)
    cause_code: Mapped[str] = mapped_column(String(64), nullable=False)
    action_taken: Mapped[str] = mapped_column(Text, nullable=False)
    downtime_min: Mapped[int] = mapped_column(Integer, nullable=False)
    root_cause_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    closed_by: Mapped[str] = mapped_column(String(120), nullable=False)

    work_order: Mapped['WorkOrderModel'] = relationship(back_populates='repair_record')

    def to_dict(self) -> dict[str, Any]:
        return {
            'wo_id': self.wo_id, 'cause_code': self.cause_code, 'action_taken': self.action_taken,
            'downtime_min': self.downtime_min, 'root_cause_text': self.root_cause_text, 'closed_by': self.closed_by,
        }


class SpareStockModel(Base):
    __tablename__ = 'spare_stock'
    __table_args__ = (
        CheckConstraint('stock_qty >= 0', name='chk_spare_stock_qty'),
        CheckConstraint('unit_cost >= 0', name='chk_spare_stock_cost'),
        UniqueConstraint('part_no', 'unit_cost', name='uq_spare_stock_part_cost'),
    )

    part_no: Mapped[str] = mapped_column(String(50), primary_key=True)
    stock_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    part_issues: Mapped[list['PartIssueModel']] = relationship(
        back_populates='spare_stock',
        foreign_keys='PartIssueModel.part_no',
    )

    def to_dict(self) -> dict[str, Any]:
        return {'part_no': self.part_no, 'stock_qty': self.stock_qty, 'unit_cost': float(self.unit_cost)}


class PartIssueModel(Base):
    __tablename__ = 'part_issue'
    __table_args__ = (
        CheckConstraint('qty >= 1', name='chk_part_qty'),
        CheckConstraint('unit_cost >= 0', name='chk_part_cost'),
        ForeignKeyConstraint(
            ['part_no', 'unit_cost'],
            ['spare_stock.part_no', 'spare_stock.unit_cost'],
            name='fk_part_stock_cost',
            ondelete='RESTRICT',
        ),
    )

    id: Mapped[int] = mapped_column(_SQLITE_PK_BIGINT, primary_key=True, autoincrement=True)
    wo_id: Mapped[str] = mapped_column(CHAR(36), ForeignKey('work_order.wo_id', ondelete='RESTRICT'), nullable=False, index=True)
    part_no: Mapped[str] = mapped_column(String(50), ForeignKey('spare_stock.part_no', name='fk_part_stock', ondelete='RESTRICT'), nullable=False, index=True)
    qty: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    work_order: Mapped['WorkOrderModel'] = relationship(back_populates='part_issues')
    spare_stock: Mapped['SpareStockModel'] = relationship(
        back_populates='part_issues',
        foreign_keys=[part_no],
    )

    def to_dict(self) -> dict[str, Any]:
        return {
            'id': self.id, 'wo_id': self.wo_id, 'part_no': self.part_no,
            'qty': self.qty, 'unit_cost': float(self.unit_cost),
        }
