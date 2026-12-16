"""ORM CRUD routes for Authors, Books, and Members (S2-T26)."""

from typing import Any

from flask import Blueprint, jsonify, request
from flask.typing import ResponseReturnValue
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app import db
from app.models import Author, Book, Member

library_bp = Blueprint('library', __name__)


def _json_obj(*required: str) -> tuple[dict[str, Any] | None, ResponseReturnValue | None]:
    body: Any = request.get_json(silent=True)
    if not isinstance(body, dict) or any(not str(body.get(k, '')).strip() for k in required):
        return None, (jsonify({'error': f"missing required fields: {', '.join(required)}"}), 400)
    return body, None


@library_bp.route('/authors', methods=['GET'])
def list_authors() -> ResponseReturnValue:
    authors = db.session.scalars(select(Author).order_by(Author.id)).all()
    return jsonify([a.to_dict() for a in authors]), 200


@library_bp.route('/authors', methods=['POST'])
def create_author() -> ResponseReturnValue:
    body, err = _json_obj('name')
    if err or body is None:
        return err  # type: ignore[return-value]
    author = Author(name=str(body['name']).strip(), country=str(body.get('country', 'Unknown')).strip())
    db.session.add(author)
    db.session.commit()
    return jsonify(author.to_dict()), 201


@library_bp.route('/authors/<int:author_id>/books', methods=['GET'])
def list_author_books(author_id: int) -> ResponseReturnValue:
    author = db.session.get(Author, author_id)
    if author is None:
        return jsonify({'error': 'Author not found'}), 404
    return jsonify([b.to_dict() for b in author.books]), 200


@library_bp.route('/books', methods=['GET'])
def list_books() -> ResponseReturnValue:
    books = db.session.scalars(select(Book).order_by(Book.id)).all()
    return jsonify([b.to_dict() for b in books]), 200


@library_bp.route('/books', methods=['POST'])
def create_book() -> ResponseReturnValue:
    body, err = _json_obj('title', 'published_year', 'author_id')
    if err or body is None:
        return err  # type: ignore[return-value]
    author = db.session.get(Author, int(body['author_id']))
    if author is None:
        return jsonify({'error': 'Author not found'}), 404
    isbn = str(body['isbn']).strip() if body.get('isbn') is not None else None
    book = Book(title=str(body['title']).strip(), published_year=int(body['published_year']), isbn=isbn, author=author)
    db.session.add(book)
    db.session.commit()
    return jsonify(book.to_dict()), 201


@library_bp.route('/books/<int:book_id>', methods=['PUT'])
def update_book(book_id: int) -> ResponseReturnValue:
    book = db.session.get(Book, book_id)
    if book is None:
        return jsonify({'error': 'Book not found'}), 404
    body, err = _json_obj('title')
    if err or body is None:
        return err  # type: ignore[return-value]
    book.title = str(body['title']).strip()
    if 'published_year' in body:
        book.published_year = int(body['published_year'])
    db.session.commit()
    return jsonify(book.to_dict()), 200


@library_bp.route('/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id: int) -> ResponseReturnValue:
    book = db.session.get(Book, book_id)
    if book is None:
        return jsonify({'error': 'Book not found'}), 404
    db.session.delete(book)
    db.session.commit()
    return '', 204


@library_bp.route('/members', methods=['GET'])
def list_members() -> ResponseReturnValue:
    members = db.session.scalars(select(Member).order_by(Member.id)).all()
    return jsonify([m.to_dict() for m in members]), 200


@library_bp.route('/members', methods=['POST'])
def create_member() -> ResponseReturnValue:
    body, err = _json_obj('full_name', 'email')
    if err or body is None:
        return err  # type: ignore[return-value]
    member = Member(full_name=str(body['full_name']).strip(), email=str(body['email']).strip())
    db.session.add(member)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Email already registered'}), 409
    return jsonify(member.to_dict()), 201
