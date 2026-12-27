"""Day 23 Assignment 2 proof: the N+1 loop, before and after joinedload.

Run from Day_17_18_23:
    python n_plus_one_proof.py

SQLALCHEMY_ECHO=True makes SQLAlchemy log every SQL statement to stdout. A
logging handler on the same "sqlalchemy.engine.Engine" logger counts those
records, so the statement count is measured rather than counted by eye.
The loop itself is identical in both passes; only the query changes.
"""

import logging

from sqlalchemy.orm import joinedload

from api import create_app
from api.extensions import db
from api.models import Author, Book


class StatementCounter(logging.Handler):
    """Counts the SQL statements SQLAlchemy logs through its engine logger."""

    VERBS = ("SELECT", "INSERT", "UPDATE", "DELETE")

    def __init__(self):
        super().__init__(level=logging.INFO)
        self.statements = []

    def emit(self, record):
        message = record.getMessage().lstrip()
        if message.upper().startswith(self.VERBS):
            self.statements.append(message)

    def reset(self):
        self.statements.clear()


# In-memory SQLite + echo on. The override must be passed to create_app() so
# it is in place before db.init_app() builds the engine.
app = create_app("config.TestConfig", SQLALCHEMY_ECHO=True)
print("SQLALCHEMY_ECHO =", app.config["SQLALCHEMY_ECHO"])

counter = StatementCounter()
logging.getLogger("sqlalchemy.engine.Engine").addHandler(counter)

with app.app_context():
    db.create_all()

    # Seed data: 3 authors, 6 books (2 / 2 / 2).
    adichie = Author(name="Chimamanda Ngozi Adichie", country="Nigeria")
    murakami = Author(name="Haruki Murakami", country="Japan")
    sanderson = Author(name="Brandon Sanderson", country="USA")
    db.session.add_all([adichie, murakami, sanderson])
    db.session.flush()  # assigns ids without ending the transaction

    db.session.add_all(
        [
            Book(title="Half of a Yellow Sun", published_year=2006, isbn="9780007200283", author=adichie),
            Book(title="Americanah", published_year=2013, isbn="9780307271082", author=adichie),
            Book(title="Norwegian Wood", published_year=1987, isbn="9780375704024", author=murakami),
            Book(title="Kafka on the Shore", published_year=2002, isbn="9781400079278", author=murakami),
            Book(title="Tress of the Emerald Sea", published_year=2023, isbn="9781250899668", author=sanderson),
            Book(title="The Lost Metal", published_year=2022, isbn="9780765377085", author=sanderson),
        ]
    )
    db.session.commit()

    # Start each measurement with a fresh session so nothing is cached.
    db.session.remove()

    # -----------------------------------------------------------------------
    # Task 2: plain loop -> N+1 statements
    # -----------------------------------------------------------------------
    counter.reset()
    print("\n=== BEFORE joinedload: Author.query.all() ===")
    print(f"--- statements start ---")
    before_rows = []
    for author in Author.query.all():
        before_rows.append((author.name, len(author.books)))
    print(f"--- statements end ---")
    before_count = len(counter.statements)
    for name, count in before_rows:
        print(f"{name}: {count} book(s)")
    print(f"SQL statements printed: {before_count}  (1 for authors + 3 authors' books)")

    # -----------------------------------------------------------------------
    # Task 3: SAME loop, query eager-loads Author.books -> 1 statement
    # -----------------------------------------------------------------------
    db.session.remove()
    counter.reset()
    print("\n=== AFTER joinedload: Author.query.options(joinedload(Author.books)).all() ===")
    print(f"--- statements start ---")
    after_rows = []
    for author in Author.query.options(joinedload(Author.books)).all():
        after_rows.append((author.name, len(author.books)))
    print(f"--- statements end ---")
    after_count = len(counter.statements)
    for name, count in after_rows:
        print(f"{name}: {count} book(s)")
    print(f"SQL statements printed: {after_count}")

    # Sanity: same data both ways, and both sides of the relationship work.
    print("\nsame results both ways:", before_rows == after_rows)
    book = Book.query.filter_by(title="Norwegian Wood").one()
    print("book.author ->", book.author.name)
    print("author.books ->", [b.title for b in book.author.books])
    print("\nSUMMARY: before =", before_count, "statements, after =", after_count)
