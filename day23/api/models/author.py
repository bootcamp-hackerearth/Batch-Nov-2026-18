"""Assignment 1: Author model translated from Day 19 SQL DDL (Day 23)."""

from extensions import db

# Original Day 19 CREATE TABLE authors:
# CREATE TABLE authors (
#     id INT AUTO_INCREMENT PRIMARY KEY,   -> primary_key=True
#     name VARCHAR(100) NOT NULL,          -> db.String(100), nullable=False
#     country VARCHAR(80) NOT NULL         -> db.String(80), nullable=False
# );


class Author(db.Model):  # type: ignore[name-defined]
    __tablename__ = 'authors'

    id = db.Column(db.Integer, primary_key=True)                        # INT AUTO_INCREMENT PRIMARY KEY
    name = db.Column(db.String(100), nullable=False, unique=True)       # VARCHAR(100) NOT NULL UNIQUE
    country = db.Column(db.String(80), nullable=False)                  # VARCHAR(80) NOT NULL

    books = db.relationship('Book', back_populates='author')

    def to_dict(self) -> dict[str, object]:
        return {'id': self.id, 'name': self.name, 'country': self.country}


# Stretch (SQLALCHEMY_ECHO=True output on select(Author)):
# SELECT authors.id, authors.name, authors.country FROM authors
# Identical to hand-written SQL except SQLAlchemy explicitly lists every column.

# Reflection:
# SQLAlchemy Column arguments cannot directly express Day 19 CHECK constraints like
# CHECK (published_year BETWEEN 1450 AND 2100); structural rules live in Columns, while
# value-range checks belong in db.CheckConstraint(__table_args__) or Python validators.
