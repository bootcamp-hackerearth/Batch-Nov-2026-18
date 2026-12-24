
from flask import Flask
from sqlalchemy.orm import joinedload

from config import Config
from api.extensions import db
from api.models import Author, Book


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.route("/")
    def home():
        return {
            "message": "Day 23 Assignment 2 is working!"
        }

    # Demonstrate N+1 problem
    @app.route("/authors/n-plus-one")
    def authors_n_plus_one():
        authors = db.session.scalars(
            db.select(Author)
        ).all()

        result = []

        for author in authors:
            result.append({
                "author_name": author.author_name,
                "books": [book.to_dict() for book in author.books]
            })

        return {"data": result}

    # Optimized query using joinedload
    @app.route("/authors/optimized")
    def authors_optimized():
        authors = db.session.scalars(
            db.select(Author).options(
                joinedload(Author.books)
            )
        ).unique().all()

        result = []

        for author in authors:
            result.append({
                "author_name": author.author_name,
                "books": [book.to_dict() for book in author.books]
            })

        return {"data": result}

    # Get all books with their authors
    @app.route("/books")
    def get_books():
        books = db.session.scalars(
            db.select(Book).options(
                joinedload(Book.author)
            )
        ).all()

        return {
            "data": [
                {
                    **book.to_dict(),
                    "author_name": book.author.author_name
                }
                for book in books
            ]
        }

    return app
