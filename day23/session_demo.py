"""Assignment 3: SQLAlchemy session CRUD, atomic pair, rollback, and error recovery (Day 23)."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from api.models.author import Author
from api.models.book import Book
from extensions import db


def run_session_demo() -> dict[str, object]:
    """Demonstrate add/commit, tracked attribute update, atomic commit, rollback, and IntegrityError recovery."""
    # 1. Add and commit a single Author -> auto-generated id appears after commit
    author = Author(name='Martin Kleppmann', country='UK')
    db.session.add(author)
    db.session.commit()
    created_id = author.id

    # 2. Fetch, update attribute without calling add(), commit, and re-verify
    fetched = db.session.get(Author, created_id)
    assert fetched is not None
    fetched.country = 'United Kingdom'
    db.session.commit()
    reloaded = db.session.get(Author, created_id)
    updated_country = reloaded.country if reloaded else None

    # 3a. Atomic multi-step pair (Author + Book in ONE commit)
    saved_author = Author(name='Luciano Ramalho', country='Brazil')
    db.session.add(saved_author)
    db.session.flush()  # Assigns saved_author.id inside the open transaction before Book insert
    db.session.add(Book(title='Fluent Python', isbn='978-1492056355', published_year=2022, author_id=saved_author.id))
    db.session.commit()

    # 3b. Repeat exact pair but rollback instead of commit -> neither row exists
    temp_author = Author(name='Ghost Author', country='Nowhere')
    db.session.add(temp_author)
    db.session.flush()
    db.session.add(Book(title='Ghost Book', isbn='978-0000000001', published_year=2024, author_id=temp_author.id))
    db.session.rollback()

    ghost_author = db.session.execute(select(Author).where(Author.name == 'Ghost Author')).scalar_one_or_none()
    ghost_book = db.session.execute(select(Book).where(Book.isbn == '978-0000000001')).scalar_one_or_none()

    # Stretch: Catch IntegrityError (duplicate unique ISBN), rollback, then insert valid row
    try:
        db.session.add(Book(title='Dup ISBN', isbn='978-1492056355', published_year=2023, author_id=saved_author.id))
        db.session.commit()
    except IntegrityError:
        db.session.rollback()

    recovered_book = Book(title='Recovered Book', isbn='978-0134853987', published_year=2019, author_id=created_id)
    db.session.add(recovered_book)
    db.session.commit()

    return {
        'created_id': created_id,
        'updated_country': updated_country,
        'ghost_author_exists': ghost_author is not None,
        'ghost_book_exists': ghost_book is not None,
        'recovered_book_id': recovered_book.id,
    }


# Reflection:
# db.session.add/commit/rollback provides the exact same Atomicity guarantee as Day 22's
# START TRANSACTION/COMMIT/ROLLBACK because SQLAlchemy executes COMMIT or ROLLBACK on the
# underlying MySQL/SQLite transaction—only the API changes from raw SQL strings to Python objects.
