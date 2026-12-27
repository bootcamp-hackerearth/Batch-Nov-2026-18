"""SQLAlchemy model for library_practice.books + its link to Author."""

from api.extensions import db


# ===========================================================================
# ORIGINAL Day 19 statement (Day_19/assignment3_foreignkeys.sql), unchanged
# ===========================================================================
#
#   CREATE TABLE books (
#       id INT AUTO_INCREMENT PRIMARY KEY,
#       title VARCHAR(255) NOT NULL,
#       published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
#       isbn CHAR(13) NOT NULL UNIQUE,
#       status VARCHAR(20) NOT NULL DEFAULT 'unrated',
#       author_id INT NOT NULL,
#       FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
#   );
#
# Annotated line by line with the Python that replaces it:
#
#   CREATE TABLE books (                    -- class Book(db.Model), __tablename__ = "books"
#       id INT AUTO_INCREMENT PRIMARY KEY,  -- db.Column(db.Integer, primary_key=True, autoincrement=True)
#       title VARCHAR(255) NOT NULL,        -- db.Column(db.String(255), nullable=False)
#       published_year INT NOT NULL         -- db.Column(db.Integer, nullable=False) + CheckConstraint(...)
#           CHECK (published_year BETWEEN 1450 AND 2100),
#       isbn CHAR(13) NOT NULL UNIQUE,      -- db.Column(db.CHAR(13), nullable=False, unique=True)
#       status VARCHAR(20) NOT NULL         -- db.Column(db.String(20), nullable=False, server_default="unrated")
#           DEFAULT 'unrated',
#       author_id INT NOT NULL,             -- db.Column(db.Integer, db.ForeignKey("authors.id", ondelete="RESTRICT"), nullable=False)
#       FOREIGN KEY (author_id)             -- the db.ForeignKey(...) above; ondelete="RESTRICT" = the ON DELETE RESTRICT clause
#           REFERENCES authors(id) ON DELETE RESTRICT
#   );
#
# The relationship is NOT a column: Book.author / Author.books are ORM-only
# attributes that follow author_id, and back_populates names the attribute on
# the other class. They add no SQL to CREATE TABLE.
# ===========================================================================


class Book(db.Model):
    """One row of library_practice.books.

    Columns match the Day 19 CREATE TABLE:
        id             INT AUTO_INCREMENT PRIMARY KEY
        title          VARCHAR(255) NOT NULL
        published_year INT NOT NULL CHECK (1450..2100)
        isbn           CHAR(13) NOT NULL UNIQUE
        status         VARCHAR(20) NOT NULL DEFAULT 'unrated'
        author_id      INT NOT NULL, FK -> authors(id) ON DELETE RESTRICT
    """

    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(255), nullable=False)
    published_year = db.Column(db.Integer, nullable=False)
    isbn = db.Column(db.CHAR(13), nullable=False, unique=True)
    status = db.Column(db.String(20), nullable=False, server_default="unrated")
    author_id = db.Column(
        db.Integer,
        db.ForeignKey("authors.id", ondelete="RESTRICT"),
        nullable=False,
    )

    __table_args__ = (
        db.CheckConstraint(
            "published_year BETWEEN 1450 AND 2100",
            name="books_published_year_check",
        ),
    )

    # Many books -> one author. back_populates="books" matches Author.books,
    # so author.books and book.author are two views of the same relationship:
    #   book.author     -> the parent Author object
    #   author.books    -> list[Book] for that author
    # Loading is lazy (the default): the first access to book.author, or to
    # author.books, issues a SELECT for each row/author that is not already
    # loaded in the session. joinedload(Book.author) or joinedload(Author.books)
    # turns the separate SELECTs into one JOIN.
    author = db.relationship("Author", back_populates="books")

    def to_dict(self) -> dict:
        """JSON-safe representation of one book row.

        Deliberately does NOT touch self.author: calling this on a list of
        books would otherwise trigger one extra SELECT per book (the same N+1
        problem as author.books). Include the author name only when the query
        eager-loads the relationship.
        """
        return {
            "id": self.id,
            "title": self.title,
            "published_year": self.published_year,
            "isbn": self.isbn,
            "status": self.status,
            "author_id": self.author_id,
        }

    def __repr__(self) -> str:
        return f"<Book id={self.id} title={self.title!r} author_id={self.author_id}>"


# ---------------------------------------------------------------------------
# Assignment 2 proof - the N+1 loop, before and after joinedload.
#
# Actually run from Day_17_18_23 (script: n_plus_one_proof.py) against the
# TestConfig in-memory SQLite database with SQLALCHEMY_ECHO=True and 3 seeded
# authors (2 books each). The loop body is identical in both passes:
#
#     for author in Author.query.all():          # BEFORE
#         print(author.name, len(author.books))
#
#     for author in Author.query.options(joinedload(Author.books)).all():  # AFTER
#         print(author.name, len(author.books))
#
# SQLALCHEMY_ECHO = True
#
# BEFORE joinedload - statements SQLAlchemy printed for the loop:
#   1 x  SELECT authors.id ..., authors.name ..., authors.country FROM authors
#   3 x  SELECT books.id, ... FROM books WHERE ? = books.author_id   (1, 2, 3)
#   --> 4 SQL statements printed  =  1 + N  with N = 3 authors  (the N+1 pattern)
#   The first SELECT loads the authors. Then, for each author, len(author.books)
#   triggers a lazy SELECT of that author's books - one extra round trip per
#   author even though every book could have been fetched up front.
#
# AFTER joinedload - SAME loop, one statement:
#   1 x  SELECT authors.id ..., books_1.id ..., books_1.title ...
#        FROM authors LEFT OUTER JOIN books AS books_1
#        ON authors.id = books_1.author_id
#   --> 1 SQL statement printed  (not 1 per author)
#   joinedload(Author.books) tells the author query to fetch the related books
#   in the same SQL statement; the collection is already populated when
#   len(author.books) is called, so the loop fires zero lazy loads.
#
# Loop output, identical in both passes:
#   Chimamanda Ngozi Adichie: 2 book(s)
#   Haruki Murakami: 2 book(s)
#   Brandon Sanderson: 2 book(s)
#   same results both ways: True
#
# Both relationship directions verified:
#   book.author  -> Haruki Murakami
#   author.books -> ['Norwegian Wood', 'Kafka on the Shore']
# SUMMARY: before = 4 statements, after = 1
#
# Note: joinedload on a collection emits a LEFT OUTER JOIN, so the parent
# columns repeat in the SQL result; the ORM de-duplicates the Author objects
# back into one parent with a list of books. For very large collections
# selectinload issues one extra query in total (2 statements, not N+1) and is
# sometimes preferred, but joinedload is the fix requested here.
# ---------------------------------------------------------------------------
