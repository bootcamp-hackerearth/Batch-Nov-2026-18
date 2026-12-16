"""Tests for S2-T26 ORM models, 1-to-many relationship, and Flask CRUD."""

from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app


@pytest.fixture
def client():
    app = create_app('sqlite:///:memory:')
    return app.test_client()


def test_author_book_member_orm_crud(client):
    a = client.post('/api/authors', json={'name': 'Martin Fowler', 'country': 'UK'})
    assert a.status_code == 201
    aid = a.get_json()['id']

    b = client.post('/api/books', json={'title': 'Refactoring', 'published_year': 2018, 'author_id': aid, 'isbn': '978-0134757599'})
    assert b.status_code == 201 and b.get_json()['author_name'] == 'Martin Fowler' and b.get_json()['isbn'] == '978-0134757599'
    bid = b.get_json()['id']

    assert client.get(f'/api/authors/{aid}/books').get_json()[0]['title'] == 'Refactoring'
    assert client.put(f'/api/books/{bid}', json={'title': 'Refactoring (2nd Ed)'}).status_code == 200
    assert client.get('/api/books').get_json()[0]['title'] == 'Refactoring (2nd Ed)'

    m = client.post('/api/members', json={'full_name': 'Anna Mathews', 'email': 'anna@example.com'})
    assert m.status_code == 201
    assert client.post('/api/members', json={'full_name': 'Dup', 'email': 'anna@example.com'}).status_code == 409
    assert client.delete(f'/api/books/{bid}').status_code == 204
