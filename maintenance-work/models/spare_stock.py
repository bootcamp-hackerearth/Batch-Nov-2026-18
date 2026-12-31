from sqlalchemy import Column, String, Integer, Numeric, CheckConstraint
from .base import Base


class SpareStock(Base):
    __tablename__ = "spare_stock"

    part_no = Column(String(50), primary_key=True)
    stock_qty = Column(Integer, nullable=False)
    unit_cost = Column(Numeric(12, 2), nullable=False)

    __table_args__ = (
        CheckConstraint("stock_qty >= 0", name="check_stock_qty"),
        CheckConstraint("unit_cost >= 0", name="check_stock_cost"),
    )