"""Trainee ORM model mapped to MySQL/SQLite (Day 23/24)."""

from typing import TYPE_CHECKING, Any

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from extensions import Base

if TYPE_CHECKING:
    from api.models.batch import Batch


class Trainee(Base):
    __tablename__ = 'trainees'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(160), unique=True, nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    batch_id: Mapped[int] = mapped_column(ForeignKey('batches.id'), nullable=False)

    batch: Mapped['Batch'] = relationship(back_populates='trainees')

    def to_dict(self) -> dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'score': self.score,
            'batch_id': self.batch_id,
        }
