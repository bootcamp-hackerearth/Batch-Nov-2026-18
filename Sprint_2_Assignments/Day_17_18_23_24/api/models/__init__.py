"""SQLAlchemy models for the library_practice schema.

Importing the package imports Author, Book and Trainee so all are registered
on db.metadata before db.create_all() runs.
"""

from api.models.author import Author
from api.models.book import Book
from api.models.trainee import Trainee

__all__ = ["Author", "Book", "Trainee"]
