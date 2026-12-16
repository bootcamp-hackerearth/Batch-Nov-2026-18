
import uuid

from sqlalchemy import (
    Column, String, DateTime, ForeignKey,
    CheckConstraint, Boolean, Text
)

from .base import Base


class WorkOrder(Base):
    __tablename__ = "work_order"

    wo_id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    request_id = Column(
        String(36),
        ForeignKey("breakdown_request.request_id"),
        nullable=False
    )

    asset_id = Column(
        String(50),
        ForeignKey("asset.asset_id"),
        nullable=False
    )

    status = Column(String(20), nullable=False)
    skill_required = Column(String(100), nullable=False)
    technician_id = Column(String(50), nullable=True)

    lock_out_confirmed = Column(Boolean, nullable=False, default=False)
    lock_number = Column(String(50), nullable=True)

    action_taken = Column(Text, nullable=True)

    due_by = Column(DateTime(timezone=True), nullable=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    closed_at = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint(
            "status IN ('new','assigned','in_progress',"
            "'waiting_parts','completed','closed')",
            name="check_work_order_status"
        ),
    )
