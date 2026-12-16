"""SQLAlchemy 2.0 ORM models: Author, Book, and Member (S2-T26)."""

from typing import Any

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db


class Author(db.Model):  # type: ignore[name-defined]
    __tablename__ = 'authors'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    country: Mapped[str] = mapped_column(String(80), nullable=False, default='Unknown')

    books: Mapped[list['Book']] = relationship(back_populates='author', cascade='all, delete-orphan')

    def to_dict(self) -> dict[str, Any]:
        return {'id': self.id, 'name': self.name, 'country': self.country}


class Book(db.Model):  # type: ignore[name-defined]
    __tablename__ = 'books'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    published_year: Mapped[int] = mapped_column(Integer, nullable=False)
    isbn: Mapped[str | None] = mapped_column(String(32), nullable=True)
    author_id: Mapped[int] = mapped_column(ForeignKey('authors.id'), nullable=False)

    author: Mapped['Author'] = relationship(back_populates='books')

    def to_dict(self) -> dict[str, Any]:
        return {
            'id': self.id,
            'title': self.title,
            'published_year': self.published_year,
            'isbn': self.isbn,
            'author_id': self.author_id,
            'author_name': self.author.name if self.author else None,
        }


class Member(db.Model):  # type: ignore[name-defined]
    __tablename__ = 'members'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(160), unique=True, nullable=False)

    def to_dict(self) -> dict[str, Any]:
        return {'id': self.id, 'full_name': self.full_name, 'email': self.email}
