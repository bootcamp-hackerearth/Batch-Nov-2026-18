
from api import create_app
from api.extensions import db
from api.models import Author, Book

app = create_app("config.TestConfig")

with app.app_context():
    db.create_all()

    # -----------------------------------------------------------------------
    # Task 1: create a new Author via db.session.add() + commit()
    # -----------------------------------------------------------------------
    print("=== Task 1: create Author ===")
    author = Author(name="Chimamanda Adichie", country="Nigeria")
    print("before commit, id =", author.id)      # None: not assigned yet
    db.session.add(author)
    db.session.commit()
    author_id = author.id
    print(f"after commit: id={author_id} (auto-generated), name={author.name!r}")

    # -----------------------------------------------------------------------
    # Task 2: fetch it, change an attribute directly, commit, fresh query
    # -----------------------------------------------------------------------
    print("\n=== Task 2: direct attribute change on a persistent object ===")
    fetched = db.session.get(Author, author_id)
    print("fetched:", fetched.to_dict())

    # No add()/add_all() call: the object was loaded through THIS session, so
    # the session's identity map is already tracking it ("persistent" state).
    # Changing an attribute marks it dirty; the next flush (here at commit)
    # emits UPDATE authors SET ... WHERE id = ?.
    fetched.name = "Chimamanda Ngozi Adichie"
    print("changed in memory (not committed yet):", fetched.name)
    db.session.commit()
    print("committed; session committed the UPDATE automatically")

    # Fresh query in a brand-new session so we read the database, not the
    # identity map or an in-memory object from the previous session.
    db.session.remove()
    fresh = db.session.get(Author, author_id)
    print("fresh session query:", fresh.to_dict())
    assert fresh.name == "Chimamanda Ngozi Adichie", "update did not persist"

    # -----------------------------------------------------------------------
    # Task 3a: Author + first Book in the SAME transaction, one COMMIT
    # -----------------------------------------------------------------------
    print("\n=== Task 3a: two-step insert, ONE commit ===")
    tx_author = Author(name="Octavia E. Butler", country="USA")
    db.session.add(tx_author)
    db.session.flush()   # runs INSERT for the author inside the transaction so
                         # tx_author.id exists (still uncommitted!)
    print(f"flushed author: tx_author.id={tx_author.id} (not committed yet)")

    tx_book = Book(
        title="Kindred",
        published_year=1979,
        isbn="9780807083697",
        author_id=tx_author.id,
    )
    db.session.add(tx_book)
    db.session.commit()  # ONE commit makes both INSERTs permanent (or neither)
    print(f"committed: author id={tx_author.id}, book id={tx_book.id}")
    committed_author_id, committed_book_id = tx_author.id, tx_book.id

    db.session.remove()
    check_author = db.session.get(Author, committed_author_id)
    check_book = db.session.get(Book, committed_book_id)
    print("queried back -> author:", check_author.to_dict())
    print("queried back -> book  :", check_book.to_dict())

    # -----------------------------------------------------------------------
    # Task 3b: the EXACT SAME pattern, but db.session.rollback() instead of commit()
    # -----------------------------------------------------------------------
    print("\n=== Task 3b: identical pattern, ROLLBACK instead of commit ===")
    rb_author = Author(name="N. K. Jemisin", country="USA")
    db.session.add(rb_author)
    db.session.flush()   # author gets an id here, but nothing is committed
    rb_author_id = rb_author.id
    print(f"flushed author: rb_author.id={rb_author_id} (not committed)")

    rb_book = Book(
        title="The Fifth Season",
        published_year=2015,
        isbn="9780316229296",
        author_id=rb_author_id,
    )
    db.session.add(rb_book)
    db.session.flush()   # book gets an id too, still uncommitted
    rb_book_id = rb_book.id
    print(f"flushed book  : rb_book.id={rb_book_id} (not committed)")

    # Instead of commit(): undo everything since the transaction began.
    db.session.rollback()
    print("rolled back (no commit was called)")

    db.session.remove()
    gone_author_by_id = db.session.get(Author, rb_author_id)
    gone_author_by_name = Author.query.filter_by(name="N. K. Jemisin").first()
    gone_book_by_id = db.session.get(Book, rb_book_id)
    gone_book_by_isbn = Book.query.filter_by(isbn="9780316229296").first()
    print("author by id   :", gone_author_by_id)
    print("author by name :", gone_author_by_name)
    print("book by id     :", gone_book_by_id)
    print("book by isbn   :", gone_book_by_isbn)

    total_authors = db.session.query(Author).count()
    total_books = db.session.query(Book).count()
    print(f"row counts now : authors={total_authors}, books={total_books}")
    assert (
        gone_author_by_id is None
        and gone_author_by_name is None
        and gone_book_by_id is None
        and gone_book_by_isbn is None
    ), "rollback did not undo the flushed rows"

    # -----------------------------------------------------------------------
    # Final state of the scratch database
    # -----------------------------------------------------------------------
    print("\n=== Final rows ===")
    for a in db.session.query(Author).order_by(Author.id).all():
        print("AUTHOR", a.to_dict())
    for b in db.session.query(Book).order_by(Book.id).all():
        print("BOOK  ", b.to_dict())
    print("\nALL ASSERTIONS PASSED")


# ---------------------------------------------------------------------------
# Proof - actual output of `python session_scratch.py` (TestConfig in-memory):
#
# === Task 1: create Author ===
# before commit, id = None
# after commit: id=1 (auto-generated), name='Chimamanda Adichie'
#
# === Task 2: direct attribute change on a persistent object ===
# fetched: {'id': 1, 'name': 'Chimamanda Adichie', 'country': 'Nigeria'}
# changed in memory (not committed yet): Chimamanda Ngozi Adichie
# committed; session committed the UPDATE automatically
# fresh session query: {'id': 1, 'name': 'Chimamanda Ngozi Adichie', 'country': 'Nigeria'}
#
# === Task 3a: two-step insert, ONE commit ===
# flushed author: tx_author.id=2 (not committed yet)
# committed: author id=2, book id=1
# queried back -> author: {'id': 2, 'name': 'Octavia E. Butler', 'country': 'USA'}
# queried back -> book  : {'id': 1, 'title': 'Kindred', 'published_year': 1979, 'isbn': '9780807083697', 'status': 'unrated', 'author_id': 2}
#
# === Task 3b: identical pattern, ROLLBACK instead of commit ===
# flushed author: rb_author.id=3 (not committed)
# flushed book  : rb_book.id=2 (not committed)
# rolled back (no commit was called)
# author by id   : None
# author by name : None
# book by id     : None
# book by isbn   : None
# row counts now : authors=2, books=1
#
# === Final rows ===
# AUTHOR {'id': 1, 'name': 'Chimamanda Ngozi Adichie', 'country': 'Nigeria'}
# AUTHOR {'id': 2, 'name': 'Octavia E. Butler', 'country': 'USA'}
# BOOK   {'id': 1, 'title': 'Kindred', 'published_year': 1979, 'isbn': '9780807083697', 'status': 'unrated', 'author_id': 2}
#
# ALL ASSERTIONS PASSED
#
# What the output shows:
# * Task 1 - the id is None until flush/commit; after commit it is 1.
# * Task 2 - `fetched` came from db.session.get(), so it is already persistent
#   and tracked. Assigning fetched.name was enough; there was NO add() call.
#   commit() flushed the dirty attribute as UPDATE, and a new session read the
#   changed name back from the database.
# * Task 3a - flush() put the author INSERT on the transaction and assigned
#   id=2 while still uncommitted; the book was then added with author_id=2 and
#   one commit() made both rows permanent.
# * Task 3b - the identical sequence (add, flush, add, flush) followed by
#   rollback() left NO trace: both lookups by id and by natural key returned
#   None, and the final counts are 2 authors / 1 book - exactly the rows from
#   Tasks 1-2 and 3a. Note that flush had already handed out ids 3 and 2; a
#   rollback discards the rows, not the fact that ids were allocated. SQLite
#   may reuse those integer ids on the next insert; MySQL InnoDB would leave a
#   gap (auto-increment values are not rolled back). Either way, no row exists.
# * flush() != commit(): flush sends pending SQL so ids become available, but
#   only commit() makes it durable; rollback() undoes everything flushed in
#   the current transaction.
