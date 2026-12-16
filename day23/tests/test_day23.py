"""Automated tests verifying Day 23 ORM models, N+1 vs joinedload, sessions, and select()."""

from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from api import create_app
from api.models.author import Author
from api.models.book import Book, Review, compare_n_plus_one
from config import TestConfig
from extensions import db
from queries import run_select_queries
from session_demo import run_session_demo


@pytest.fixture
def app_ctx():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


def test_day23_assignments_end_to_end(app_ctx):
    # Assignment 3: Session CRUD, flush, rollback, IntegrityError recovery
    session_res = run_session_demo()
    assert session_res['updated_country'] == 'United Kingdom'
    assert session_res['ghost_author_exists'] is False
    assert session_res['ghost_book_exists'] is False
    assert session_res['recovered_book_id'] is not None

    # Add a third author with zero books + a review for N+1 and LEFT JOIN IS NULL checks
    no_books = Author(name='Sandi Metz', country='USA')
    db.session.add(no_books)
    db.session.flush()
    first_book = db.session.get(Book, 1)
    assert first_book is not None
    db.session.add(Review(book_id=first_book.id, body='Great explanation!'))
    db.session.commit()

    # Assignment 1 & 2: to_dict + N+1 (1 + 3 authors = 4) fixed to 1 query with joinedload
    assert no_books.to_dict()['name'] == 'Sandi Metz'
    assert first_book.to_dict()['title'] == 'Fluent Python'
    lazy_q, eager_q, stretch_q = compare_n_plus_one()
    assert lazy_q == 4 and eager_q == 1 and stretch_q == 1

    # Assignment 4: SQLAlchemy 2.0 select() queries, get() None, and Stretch pipeline
    q_res = run_select_queries()
    assert 'Fluent Python' in q_res['recent_books']
    assert len(q_res['page1_titles']) == 2
    assert q_res['authors_without_books'] == ['Sandi Metz']
    assert q_res['missing_author'] is None
    assert len(q_res['pipeline_rows']) == 2
