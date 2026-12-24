
from api import create_app
from api.extensions import db
from api.models import Author, Book

app = create_app()

with app.app_context():

    # Create sample authors
    author1 = Author.query.filter_by(
        author_name="J.K. Rowling"
    ).first()

    if author1 is None:
        author1 = Author(
            author_name="J.K. Rowling",
            country="United Kingdom"
        )
        db.session.add(author1)

    author2 = Author.query.filter_by(
        author_name="George Orwell"
    ).first()

    if author2 is None:
        author2 = Author(
            author_name="George Orwell",
            country="United Kingdom"
        )
        db.session.add(author2)

    author3 = Author.query.filter_by(
        author_name="R.K. Narayan"
    ).first()

    if author3 is None:
        author3 = Author(
            author_name="R.K. Narayan",
            country="India"
        )
        db.session.add(author3)

    # Ensure authors have IDs before adding books
    db.session.flush()

    sample_books = [
        ("Harry Potter and the Philosopher's Stone", 1997, 450.00, author1),
        ("Harry Potter and the Chamber of Secrets", 1998, 500.00, author1),
        ("1984", 1949, 350.00, author2),
        ("Animal Farm", 1945, 300.00, author2),
        ("Malgudi Days", 1943, 250.00, author3),
        ("The Guide", 1958, 400.00, author3)
    ]

    for title, year, price, author in sample_books:
        existing_book = Book.query.filter_by(
            title=title
        ).first()

        if existing_book is None:
            book = Book(
                title=title,
                published_year=year,
                price=price,
                author=author
            )
            db.session.add(book)

    db.session.commit()

    print("Sample authors and books inserted successfully!")
