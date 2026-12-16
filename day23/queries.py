"""Assignment 4: Five Day 20/21 SQL queries translated to SQLAlchemy 2.0 select() (Day 23)."""

from sqlalchemy import func, select

from api.models.author import Author
from api.models.book import Book
from extensions import db


def run_select_queries() -> dict[str, object]:
    """Run all five translated select() queries, db.session.get() None check, and Stretch pipeline."""
    # 1) Day 20 WHERE:
    # SELECT * FROM books WHERE published_year > 2015;
    stmt1 = select(Book).where(Book.published_year > 2015)
    recent_books = [b.title for b in db.session.execute(stmt1).scalars().all()]

    # 2) Day 20 ORDER BY + LIMIT + OFFSET:
    # SELECT * FROM books ORDER BY published_year DESC LIMIT 2 OFFSET 0;
    stmt2 = select(Book).order_by(Book.published_year.desc()).limit(2).offset(0)
    page1_titles = [b.title for b in db.session.execute(stmt2).scalars().all()]

    # 3) Day 21 INNER JOIN:
    # SELECT b.title, a.name FROM books AS b INNER JOIN authors AS a ON b.author_id = a.id;
    stmt3 = select(Book.title, Author.name).join(Author, Book.author_id == Author.id)
    books_with_authors = [(title, author) for title, author in db.session.execute(stmt3)]

    # 4) Day 21 GROUP BY + aggregate:
    # SELECT a.name, COUNT(b.id) FROM authors AS a INNER JOIN books AS b ON b.author_id = a.id GROUP BY a.id, a.name;
    stmt4 = (
        select(Author.name, func.count(Book.id))
        .join(Book, Book.author_id == Author.id)
        .group_by(Author.id, Author.name)
    )
    counts_by_author = [(name, count) for name, count in db.session.execute(stmt4)]

    # 5) Day 21 LEFT JOIN ... IS NULL:
    # SELECT a.name FROM authors AS a LEFT JOIN books AS b ON b.author_id = a.id WHERE b.id IS NULL;
    stmt5 = (
        select(Author.name)
        .outerjoin(Book, Book.author_id == Author.id)
        .where(Book.id.is_(None))
    )
    authors_without_books = list(db.session.execute(stmt5).scalars().all())

    # Task 3: db.session.get(Model, pk) returns None for missing PK instead of raising
    missing_author = db.session.get(Author, 9999)

    # Stretch: Full pipeline WHERE + JOIN + GROUP BY + ORDER BY in one select() chain
    # SELECT a.name, COUNT(b.id) AS cnt FROM authors a JOIN books b ON b.author_id = a.id
    # WHERE b.published_year > 2000 GROUP BY a.id, a.name ORDER BY cnt DESC;
    cnt_col = func.count(Book.id).label('cnt')
    stretch_stmt = (
        select(Author.name, cnt_col)
        .join(Book, Book.author_id == Author.id)
        .where(Book.published_year > 2000)
        .group_by(Author.id, Author.name)
        .order_by(cnt_col.desc())
    )
    pipeline_rows = [(name, cnt) for name, cnt in db.session.execute(stretch_stmt)]

    return {
        'recent_books': recent_books,
        'page1_titles': page1_titles,
        'books_with_authors': books_with_authors,
        'counts_by_author': counts_by_author,
        'authors_without_books': authors_without_books,
        'missing_author': missing_author,
        'pipeline_rows': pipeline_rows,
    }


# Reflection:
# Query 4 (GROUP BY + COUNT) and the full Stretch pipeline were trickier to translate because
# multi-column aggregates do not use .scalars() (returning tuples instead of ORM objects) and
# computed columns need .label() to sort with ORDER BY; deeply nested analytics or window
# functions are cases where raw SQL via text() or database views remains cleaner.
