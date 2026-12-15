from sqlalchemy import Column, String, JSON, Boolean, CheckConstraint

from .base import Base


class Technician(Base):
    __tablename__ = "technician"

    tech_id = Column(String(50), primary_key=True)
    skills = Column(JSON, nullable=False)
    zone = Column(String(50), nullable=False)
    shift = Column(String(1), nullable=False)
    on_call = Column(Boolean, nullable=False, default=False)

    __table_args__ = (
        CheckConstraint(
            "shift IN ('A','B','C')",
            name="check_technician_shift"
        ),
    )