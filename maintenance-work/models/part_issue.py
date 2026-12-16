from sqlalchemy import (
    Column,
    BigInteger,
    Integer,
    String,
    Text,
    Numeric,
    ForeignKey
)
from sqlalchemy.dialects.mysql import BIGINT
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

    part_no = Column(Text, nullable=False)
    qty = Column(Integer, nullable=False)
    unit_cost = Column(Numeric(12, 2), nullable=False)