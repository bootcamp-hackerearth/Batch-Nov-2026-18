
from api.extensions import db


class Book(db.Model):
    __tablename__ = "books"

    book_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    published_year = db.Column(db.Integer)
    price = db.Column(db.Numeric(8, 2))

    author_id = db.Column(
        db.Integer,
        db.ForeignKey("authors.author_id"),
        nullable=False
    )

    author = db.relationship(
        "Author",
        back_populates="books"
    )

    def to_dict(self):
        return {
            "book_id": self.book_id,
            "title": self.title,
            "published_year": self.published_year,
            "price": float(self.price) if self.price is not None else None,
            "author_id": self.author_id
        }
