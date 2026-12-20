"""Batch ORM model with one-to-many trainees relationship."""

from typing import TYPE_CHECKING, Any

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from extensions import Base

if TYPE_CHECKING:
    from api.models.trainee import Trainee


class Batch(Base):
    __tablename__ = 'batches'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)

    trainees: Mapped[list['Trainee']] = relationship(back_populates='batch', cascade='all, delete-orphan')

    def to_dict(self) -> dict[str, Any]:
        return {'id': self.id, 'name': self.name}
