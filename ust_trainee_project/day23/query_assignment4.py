from sqlalchemy import func, desc

from api import create_app
from api.extensions import db
from api.models import Author, Book

app = create_app()

with app.app_context():

    # ==========================================
    # TASK 1: WHERE - FILTER RECORDS
    # ==========================================

    print("\nTASK 1: WHERE - FILTER AUTHORS")

    stmt = db.select(Author).where(
        Author.country == "India"
    )

    authors = db.session.scalars(stmt).all()

    if authors:
        for author in authors:
            print(
                author.author_id,
                author.author_name,
                author.country
            )
    else:
        print("No Indian authors found.")

    # ==========================================
    # TASK 2: ORDER BY AND LIMIT
    # ==========================================

    print("\nTASK 2: ORDER BY AND LIMIT")

    stmt = (
        db.select(Book)
        .order_by(Book.price.desc())
        .limit(3)
    )

    books = db.session.scalars(stmt).all()

    print("Top 3 most expensive books:")

    for book in books:
        print(book.title, book.price)

    # ==========================================
    # TASK 3: JOIN - AUTHORS AND BOOKS
    # ==========================================

    print("\nTASK 3: JOIN AUTHORS AND BOOKS")

    stmt = (
        db.select(Author.author_name, Book.title)
        .join(Book, Author.author_id == Book.author_id)
        .order_by(Author.author_name)
    )

    results = db.session.execute(stmt).all()

    for author_name, book_title in results:
        print(
            f"Author: {author_name} | Book: {book_title}"
        )

    # ==========================================
    # TASK 4: GROUP BY AND AGGREGATE FUNCTIONS
    # ==========================================

    print("\nTASK 4: GROUP BY AND AGGREGATES")

    stmt = (
        db.select(
            Author.author_name,
            func.count(Book.book_id).label("total_books"),
            func.avg(Book.price).label("average_price")
        )
        .outerjoin(Book, Author.author_id == Book.author_id)
        .group_by(Author.author_id, Author.author_name)
        .order_by(Author.author_name)
    )

    results = db.session.execute(stmt).all()

    for author_name, total_books, average_price in results:
        average = (
            round(float(average_price), 2)
            if average_price is not None
            else 0
        )

        print(
            f"Author: {author_name} | "
            f"Total Books: {total_books} | "
            f"Average Price: {average}"
        )

    # ==========================================
    # TASK 5: GET - RETRIEVE BY PRIMARY KEY
    # ==========================================

    print("\nTASK 5: GET AUTHOR BY PRIMARY KEY")

    first_author = db.session.scalar(
        db.select(Author).order_by(Author.author_id)
    )

    if first_author:
        author = db.session.get(
            Author,
            first_author.author_id
        )

        if author:
            print("Author found!")
            print("ID:", author.author_id)
            print("Name:", author.author_name)
            print("Country:", author.country)
    else:
        print("No authors available.")

    print("\nASSIGNMENT 4 COMPLETED!")
