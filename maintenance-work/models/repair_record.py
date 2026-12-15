from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    ForeignKey,
    CheckConstraint
)

from .base import Base


class RepairRecord(Base):
    __tablename__ = "repair_record"

    wo_id = Column(
        String(36),
        ForeignKey("work_order.wo_id"),
        primary_key=True
    )

    cause_code = Column(String(100), nullable=False)
    action_taken = Column(Text, nullable=False)
    downtime_min = Column(Integer, nullable=False)
    root_cause_text = Column(Text, nullable=True)
    closed_by = Column(String(100), nullable=False)

    __table_args__ = (
        CheckConstraint(
            "downtime_min >= 0",
            name="check_repair_downtime"
        ),
    )