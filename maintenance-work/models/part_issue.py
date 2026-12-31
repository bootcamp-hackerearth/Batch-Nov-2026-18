from sqlalchemy import (
    Column,
    BigInteger,
    Integer,
    String,
    Numeric,
    CheckConstraint,
    ForeignKey
)
from .base import Base


class PartIssue(Base):
    __tablename__ = "part_issue"

    id = Column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True
    )

    wo_id = Column(
        String(36),
        ForeignKey("work_order.wo_id"),
        nullable=False
    )

    part_no = Column(
        String(50),
        ForeignKey("spare_stock.part_no"),
        nullable=False
    )

    qty = Column(Integer, nullable=False)
    unit_cost = Column(Numeric(12, 2), nullable=False)

    __table_args__ = (
        CheckConstraint("qty >= 1", name="check_part_qty"),
        CheckConstraint("unit_cost >= 0", name="check_part_unit_cost"),
    )