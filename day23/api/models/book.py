"""Assignment 2: Book & Review models, back_populates, and N+1 vs joinedload (Day 23)."""

from datetime import datetime, timezone

from sqlalchemy import event, select
from sqlalchemy.orm import joinedload

from extensions import db


class Book(db.Model):  # type: ignore[name-defined]
    __tablename__ = 'books'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    isbn = db.Column(db.String(20), nullable=False, unique=True)
    published_year = db.Column(db.Integer, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('authors.id'), nullable=False)
    rating = db.Column(db.Numeric(4, 2), nullable=True)

    author = db.relationship('Author', back_populates='books')
    reviews = db.relationship('Review', back_populates='book')

    def to_dict(self) -> dict[str, object]:
        return {
            'id': self.id,
            'title': self.title,
            'isbn': self.isbn,
            'published_year': self.published_year,
            'author_id': self.author_id,
            'rating': float(self.rating) if self.rating is not None else None,
        }


class Review(db.Model):  # type: ignore[name-defined]
    """Stretch third model for 2-level eager loading (Author -> Book -> Review)."""

    __tablename__ = 'reviews'

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    body = db.Column(db.String(300), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    book = db.relationship('Book', back_populates='reviews')

    def to_dict(self) -> dict[str, object]:
        return {'id': self.id, 'book_id': self.book_id, 'body': self.body}


def compare_n_plus_one() -> tuple[int, int, int]:
    """Measure SQL query counts before joinedload (1 + N), after joinedload (1), and 2-level Stretch (1)."""
    from api.models.author import Author

    count_box = [0]

    def _count_sql(_conn, _cursor, _stmt, _params, _ctx, _many) -> None:
        count_box[0] += 1

    engine = db.engine
    event.listen(engine, 'before_cursor_execute', _count_sql)
    try:
        # 1) Lazy loading -> 1 + N queries (1 for authors + 1 per author.books access)
        count_box[0] = 0
        for author in db.session.execute(select(Author)).scalars().all():
            _ = len(author.books)
        lazy_queries = count_box[0]

        # Clear session identity map so eager queries hit DB cleanly
        db.session.expire_all()

        # 2) Eager loading with joinedload -> 1 query total
        count_box[0] = 0
        for author in db.session.execute(select(Author).options(joinedload(Author.books))).unique().scalars().all():  # type: ignore[arg-type]
            _ = len(author.books)
        eager_queries = count_box[0]

        db.session.expire_all()

        # 3) Stretch 2-level eager loading (Author -> Book -> Review) -> still 1 query total
        count_box[0] = 0
        stmt = select(Author).options(joinedload(Author.books).joinedload(Book.reviews))  # type: ignore[arg-type]
        for author in db.session.execute(stmt).unique().scalars().all():
            for book in author.books:  # type: ignore[attr-defined]
                _ = len(book.reviews)
        two_level_queries = count_box[0]
    finally:
        event.remove(engine, 'before_cursor_execute', _count_sql)

    return lazy_queries, eager_queries, two_level_queries

# Proof output: Before joinedload = 1 + N queries (4 for 3 authors); After joinedload = 1 query total.

# Reflection:
# With 10,000 authors, lazy loading sends 10,001 separate SQL round-trips to MySQL for one
# API call, stalling response time for seconds and exhausting connection pools; joinedload
# collapses all of them into a single JOIN query.
