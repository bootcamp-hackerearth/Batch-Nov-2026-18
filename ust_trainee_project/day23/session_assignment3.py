
from sqlalchemy.exc import IntegrityError

from api import create_app
from api.extensions import db
from api.models import Author, Book

app = create_app()

with app.app_context():

    # ==========================================
    # TASK 1: INSERT AN AUTHOR
    # ==========================================

    print("\nTASK 1: INSERT AN AUTHOR")

    author = db.session.scalar(
        db.select(Author).where(
            Author.author_name == "Session Demo Author"
        )
    )

    if author is None:
        author = Author(
            author_name="Session Demo Author",
            country="India"
        )

        db.session.add(author)
        db.session.commit()

        print("Author inserted successfully!")

    else:
        print("Author already exists.")

    print("Author ID:", author.author_id)

    # ==========================================
    # TASK 2: UPDATE AN AUTHOR
    # ==========================================

    print("\nTASK 2: UPDATE AN AUTHOR")

    author = db.session.get(Author, author.author_id)

    if author:
        author.country = "United Kingdom"

        db.session.commit()

        print("Author updated successfully!")
        print("Updated country:", author.country)

    # ==========================================
    # TASK 3: CREATE AUTHOR AND BOOK TOGETHER
    # ==========================================

    print("\nTASK 3: CREATE AUTHOR AND BOOK TOGETHER")

    transaction_author = db.session.scalar(
        db.select(Author).where(
            Author.author_name == "Transaction Demo Author"
        )
    )

    if transaction_author is None:

        transaction_author = Author(
            author_name="Transaction Demo Author",
            country="India"
        )

        transaction_book = Book(
            title="Learning Database Transactions",
            published_year=2026,
            price=450.00,
            author=transaction_author
        )

        db.session.add(transaction_author)

        db.session.commit()

        print("Author and book created successfully!")

    else:
        print("Transaction demo author already exists.")

    # ==========================================
    # TASK 4: DEMONSTRATE ROLLBACK
    # ==========================================

    print("\nTASK 4: DEMONSTRATE ROLLBACK")

    rollback_author = db.session.scalar(
        db.select(Author).where(
            Author.author_name == "Rollback Test Author"
        )
    )

    if rollback_author is not None:
        db.session.delete(rollback_author)
        db.session.commit()

    rollback_author = Author(
        author_name="Rollback Test Author",
        country="India"
    )

    db.session.add(rollback_author)

    # Save the pending author INSERT inside the transaction.
    # It is not permanently committed.
    db.session.flush()

    # Find an author ID that does not exist.
    max_author_id = db.session.scalar(
        db.select(db.func.max(Author.author_id))
    ) or 0

    invalid_author_id = max_author_id + 100000

    invalid_book = Book(
        title="Book With Invalid Author",
        published_year=2026,
        price=100.00,
        author_id=invalid_author_id
    )

    db.session.add(invalid_book)

    try:
        db.session.commit()

        print("Unexpected: transaction was committed.")

    except IntegrityError:
        db.session.rollback()

        print("Foreign key error detected!")
        print("Transaction rolled back successfully.")

    # Verify that the author was also rolled back.
    check_author = db.session.scalar(
        db.select(Author).where(
            Author.author_name == "Rollback Test Author"
        )
    )

    if check_author is None:
        print("Rollback verified: author was not saved.")
    else:
        print("Rollback verification failed.")

    print("\nASSIGNMENT 3 COMPLETED!")
