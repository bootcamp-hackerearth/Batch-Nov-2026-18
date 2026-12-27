"""SQLAlchemy model for the library_practice.authors table (Day 19 schema)."""

from api.extensions import db


# ===========================================================================
# ORIGINAL Day 19 statement, copied unchanged from Day_19/assignment1_create.sql
# ===========================================================================
#
#   CREATE TABLE authors (
#       id INT AUTO_INCREMENT PRIMARY KEY,
#       name VARCHAR(100) NOT NULL,
#       country VARCHAR(60) NOT NULL
#   );
#
# ===========================================================================
# The SAME statement, annotated line by line with the Python that replaces it
# ===========================================================================
#
#   CREATE TABLE authors (                       -- class Author(db.Model) + __tablename__ = "authors"
#       id INT AUTO_INCREMENT PRIMARY KEY,       -- id = db.Column(db.Integer, primary_key=True, autoincrement=True)
#       name VARCHAR(100) NOT NULL,              -- name = db.Column(db.String(100), nullable=False)
#       country VARCHAR(60) NOT NULL             -- country = db.Column(db.String(60), nullable=False)
#   );                                           -- closing paren/; -> db.Model adds __init__, querying, metadata
#
# Piece by piece:
#   CREATE TABLE authors        -> __tablename__ = "authors" (SQLAlchemy's own default
#                                  would be "author", singular, so it is stated explicitly)
#   id INT                      -> db.Column(db.Integer, ...)   (SQL INT)
#   AUTO_INCREMENT              -> autoincrement=True           (also the default for an integer PK)
#   PRIMARY KEY                 -> primary_key=True             (implies NOT NULL + unique index)
#   name VARCHAR(100)           -> db.Column(db.String(100), ...)  (VARCHAR(100); String maps to VARCHAR on MySQL)
#   NOT NULL                    -> nullable=False               (SQLAlchemy defaults to nullable=True,
#                                                                 so NOT NULL must be spelled out)
#   country VARCHAR(60)         -> db.Column(db.String(60), ...)   (VARCHAR(60))
#   NOT NULL                    -> nullable=False
#
# Deliberately absent, because Day 19's authors table has none of them:
#   no UNIQUE on name, no CHECK, no DEFAULT, no foreign keys (on Day 19 the
#   FK lived on books.author_id, not here).
# ===========================================================================


class Author(db.Model):
    """One row of library_practice.authors.

    Mirrors the Day 19 CREATE TABLE exactly:
        id      INT AUTO_INCREMENT PRIMARY KEY
        name    VARCHAR(100) NOT NULL
        country VARCHAR(60)  NOT NULL
    """

    __tablename__ = "authors"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(60), nullable=False)

    # ORM side of books.author_id (Assignment 2). No column is added to the
    # authors table - the link lives in the child's foreign key. back_populates
    # must name the attribute on Book ("author"), and Book.author names "books"
    # back, so both sides stay in sync in memory:
    #   author.books -> list[Book]   book.author -> Author
    # lazy defaults to "select": the first author.books access per author
    # fires its own SELECT, which is the N+1 pattern until the query uses
    # joinedload (Assignment 2 Tasks 2 and 3).
    books = db.relationship("Book", back_populates="author")

    def to_dict(self) -> dict:
        """JSON-safe representation of one author row."""
        return {
            "id": self.id,
            "name": self.name,
            "country": self.country,
        }

    def __repr__(self) -> str:
        return f"<Author id={self.id} name={self.name!r}>"


# ---------------------------------------------------------------------------
# Proof (actually run from Day_17_18_23 with the TestConfig in-memory SQLite):
#
#   dev URI : sqlite:///library_practice.db     (read from .env)
#   test URI: sqlite:///:memory:                (pinned by config.TestConfig)
#   tables  : ['authors']                       (Assignment 1: only Author existed
#                                                then; with Book added it is
#                                                ['authors', 'books'])
#
#   CREATE TABLE authors (                      -- DDL SQLAlchemy compiles for
#       id INTEGER NOT NULL AUTO_INCREMENT,     -- MySQL (INTEGER is MySQL's
#       name VARCHAR(100) NOT NULL,             -- synonym for INT)
#       country VARCHAR(60) NOT NULL,
#       PRIMARY KEY (id)
#   )
#
#   columns: id INTEGER not null PK autoincrement; name VARCHAR(100) NOT NULL;
#            country VARCHAR(60) NOT NULL
#   inserted: 1 {'id': 1, 'name': 'Chimamanda Ngozi Adichie', 'country': 'Nigeria'}
#   NOT NULL check: Author(name=None, country='X') ->
#       IntegrityError: NOT NULL constraint failed: authors.name
#
#   Existing app still boots: GET / -> 200, blueprints ['batches', 'trainees'],
#   and python config_proof.py prints the same three configs as before.
# ---------------------------------------------------------------------------
