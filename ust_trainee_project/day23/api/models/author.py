
from api.extensions import db


class Author(db.Model):
    __tablename__ = "authors"

    author_id = db.Column(db.Integer, primary_key=True)
    author_name = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(50))

    books = db.relationship(
        "Book",
        back_populates="author",
        lazy="select"
    )

    def to_dict(self):
        return {
            "author_id": self.author_id,
            "author_name": self.author_name,
            "country": self.country,
            "books": [book.to_dict() for book in self.books]
        }
