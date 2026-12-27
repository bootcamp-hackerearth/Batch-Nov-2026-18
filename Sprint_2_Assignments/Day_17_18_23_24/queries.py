from sqlalchemy import func, select

from api import create_app
from api.extensions import db
from api.models import Author, Book

app = create_app("config.TestConfig")

with app.app_context():
    db.create_all()

    # -----------------------------------------------------------------------
    # Seed data: same authors/books as Day_20/assignment3_pagination.sql, so
    # the rewritten queries return the same rows they did in raw SQL.
    # -----------------------------------------------------------------------
    db.session.add_all(
        [
            Author(name="Chimamanda Ngozi Adichie", country="Nigeria"),
            Author(name="Haruki Murakami", country="Japan"),
            Author(name="Brandon Sanderson", country="USA"),
        ]
    )
    db.session.flush()

    db.session.add_all(
        [
            Book(title="Half of a Yellow Sun", published_year=2006, isbn="9780007200283", author_id=1),
            Book(title="Americanah", published_year=2013, isbn="9780307271082", author_id=1),
            Book(title="Norwegian Wood", published_year=1987, isbn="9780375704024", author_id=2),
            Book(title="Tress of the Emerald Sea", published_year=2023, isbn="9781250899668", author_id=3),
            Book(title="The Lost Metal", published_year=2022, isbn="9780765377085", author_id=3),
            Book(title="Yumi and the Nightmare Painter", published_year=2023, isbn="9781250322071", author_id=3),
        ]
    )
    db.session.commit()
    db.session.remove()  # start the reads in a fresh session

    # =======================================================================
    # Query 1 - WHERE only (Day_20/assignment4_update_delete.sql, Task 2a)
    # =======================================================================
    # SELECT id, title FROM books WHERE id IN (3, 4);
    stmt = select(Book.id, Book.title).where(Book.id.in_([3, 4]))
    rows = db.session.execute(stmt).all()
    print("\nQuery 1  WHERE-only IN            ->", [tuple(row) for row in rows])

    # =======================================================================
    # Query 2 - ORDER BY + LIMIT/OFFSET (Day_20/assignment3_pagination.sql,
    #           Task 2, page 2: rows 3..4 with per_page = 2)
    # =======================================================================
    # SELECT id, title, published_year
    # FROM books
    # ORDER BY id
    # LIMIT 2 OFFSET 2;
    stmt = (
        select(Book.id, Book.title, Book.published_year)
        .order_by(Book.id)
        .limit(2)
        .offset(2)
    )
    rows = db.session.execute(stmt).all()
    print("\nQuery 2  ORDER BY + LIMIT/OFFSET  ->", [tuple(row) for row in rows])

    # =======================================================================
    # Query 3 - INNER JOIN (day_21/assignment1_innerjoin.sql, Task 1)
    # =======================================================================
    # SELECT b.title AS book_title, a.name AS author_name
    # FROM books AS b
    # INNER JOIN authors AS a ON b.author_id = a.id
    # ORDER BY a.name, b.title;
    stmt = (
        select(
            Book.title.label("book_title"),
            Author.name.label("author_name"),
        )
        .select_from(Book)
        .join(Author, Book.author_id == Author.id)   # INNER JOIN ... ON
        .order_by(Author.name, Book.title)
    )
    rows = db.session.execute(stmt).all()
    print("\nQuery 3  INNER JOIN               ->")
    for row in rows:
        print(f"    {row.book_title:32} | {row.author_name}")

    # =======================================================================
    # Query 4 - GROUP BY with an aggregate (day_21/assignment4_aggregation.sql,
    #           Task 2c: WHERE + GROUP BY + HAVING + ORDER BY)
    # =======================================================================
    # SELECT
    #     a.name                AS author_name,
    #     COUNT(b.id)           AS book_count,
    #     AVG(b.published_year) AS avg_published_year
    # FROM authors AS a
    # JOIN books AS b ON b.author_id = a.id
    # WHERE b.published_year > 2000
    # GROUP BY a.id, a.name
    # HAVING COUNT(b.id) >= 2
    # ORDER BY book_count DESC, author_name;
    book_count = func.count(Book.id).label("book_count")
    avg_year = func.avg(Book.published_year).label("avg_published_year")
    stmt = (
        select(
            Author.name.label("author_name"),
            book_count,
            avg_year,
        )
        .select_from(Author)
        .join(Book, Book.author_id == Author.id)     # INNER JOIN
        .where(Book.published_year > 2000)           # WHERE
        .group_by(Author.id, Author.name)            # GROUP BY
        .having(book_count >= 2)                     # HAVING COUNT(b.id) >= 2
        .order_by(book_count.desc(), Author.name)    # ORDER BY
    )
    rows = db.session.execute(stmt).all()
    print("\nQuery 4  GROUP BY + aggregate      ->")
    for row in rows:
        print(f"    {row.author_name:26} | books={row.book_count} | avg_year={row.avg_published_year}")

    # =======================================================================
    # Query 5 - single-column result, read with .scalars().all()
    #           (Day_20/assignment1_insert_select.sql, Task 2c)
    # =======================================================================
    # SELECT DISTINCT author_id FROM books;
    # In SQLAlchemy 2.x SELECT DISTINCT is select(...).distinct(), not
    # select(distinct(col)) (the latter warns: unary distinct() outside an
    # aggregate).
    stmt = select(Book.author_id).distinct()
    author_ids = db.session.execute(stmt).scalars().all()
    print("\nQuery 5  DISTINCT (scalars)        ->", author_ids)
    # .scalars() takes the first column of every row, so author_ids is a plain
    # list of ints [1, 2, 3] - no Row wrappers and no (id,) one-tuples. Without
    # .scalars() the same query would give [(1,), (2,), (3,)].

    # =======================================================================
    # Task 3 - db.session.get(Model, pk) on a non-existent id returns None
    # =======================================================================
    found = db.session.get(Author, 1)
    missing = db.session.get(Author, 999)
    print("\nTask 3   session.get(Author, 1)    ->", found)
    print("Task 3   session.get(Author, 999)  ->", missing)
    assert missing is None, "get() should return None for a missing primary key"
    # No exception, no traceback: get() answers "is there a row with this PK?"
    # with the object or None. (For contrast, Query.one() / .one_or_none()
    # style calls: .one() raises NoResultFound on an empty result - get() does
    # not raise.) A "not found" case can therefore be handled with a plain
    # `if author is None: return 404`.


# ---------------------------------------------------------------------------
# Proof - actual output of `python queries.py` (TestConfig in-memory SQLite):
#
# Query 1  WHERE-only IN            -> [(3, 'Norwegian Wood'), (4, 'Tress of the Emerald Sea')]
#
# Query 2  ORDER BY + LIMIT/OFFSET  -> [(3, 'Norwegian Wood', 1987), (4, 'Tress of the Emerald Sea', 2023)]
#
# Query 3  INNER JOIN               ->
#     The Lost Metal                   | Brandon Sanderson
#     Tress of the Emerald Sea         | Brandon Sanderson
#     Yumi and the Nightmare Painter   | Brandon Sanderson
#     Americanah                       | Chimamanda Ngozi Adichie
#     Half of a Yellow Sun             | Chimamanda Ngozi Adichie
#     Norwegian Wood                   | Haruki Murakami
#
# Query 4  GROUP BY + aggregate      ->
#     Brandon Sanderson          | books=3 | avg_year=2022.6666666666667
#     Chimamanda Ngozi Adichie   | books=2 | avg_year=2009.5
#
# Query 5  DISTINCT (scalars)        -> [1, 2, 3]
#
# Task 3   session.get(Author, 1)    -> <Author id=1 name='Chimamanda Ngozi Adichie'>
# Task 3   session.get(Author, 999)  -> None
#
# Translation notes:
# * Each original SQL statement is pasted directly above its select() version,
#   so the two can be read side by side.
# * SQL -> select() building blocks used above:
#     FROM books            -> select(...) / .select_from(Book)
#     WHERE id IN (3, 4)    -> .where(Book.id.in_([3, 4]))
#     ORDER BY id           -> .order_by(Book.id)
#     LIMIT 2 OFFSET 2      -> .limit(2).offset(2)
#     INNER JOIN ... ON ... -> .join(Author, Book.author_id == Author.id)
#     GROUP BY a.id, a.name -> .group_by(Author.id, Author.name)
#     COUNT(b.id)           -> func.count(Book.id).label("book_count")
#     AVG(b.published_year) -> func.avg(Book.published_year).label("avg_published_year")
#     HAVING COUNT(...)>=2  -> .having(book_count >= 2)
#     ORDER BY book_count DESC -> .order_by(book_count.desc(), Author.name)
#     SELECT DISTINCT col   -> select(Book.author_id).distinct()
#     AS alias              -> .label("alias")
# * Query 4's avg_year prints as 2022.6666666666667 because SQLite AVG returns
#   a float; on MySQL AVG over an INT/DECIMAL column returns DECIMAL and would
#   show 2022.6667 (4 dp). Same query, different driver-level number formatting.
# * Query 5: select(Book.author_id).distinct() - NOT select(distinct(col)),
#   which SQLAlchemy 2.1 flags with SAWarning: "Column-expression-level unary
#   distinct() should not be used outside of an aggregate function."
# * Reading results: .execute(stmt).all() returns Row objects (indexable,
#   attribute-accessible, tuple()-convertible) for multi-column selects;
#   .execute(stmt).scalars().all() unwraps single-column results into plain
#   values ([1, 2, 3] instead of [(1,), (2,), (3,)]).
# * Task 3: db.session.get(Author, 999) returned None and did not raise; only
#   the existing id 1 came back as an Author instance. Handling a missing row
#   is therefore an `is None` check, not a try/except.
