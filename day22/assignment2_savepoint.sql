-- Assignment 2: SAVEPOINT (MySQL 8.4)
USE library_practice;

-- 1. Insert THREE books in one transaction with SAVEPOINT checkpoints
START TRANSACTION;

INSERT INTO books (title, isbn, published_year, author_id, price)
VALUES ('Patterns of Enterprise Architecture', '978-0321127426', 2002, 3, 52.00);
SAVEPOINT after_book1;

INSERT INTO books (title, isbn, published_year, author_id, price)
VALUES ('Refactoring', '978-0134757599', 2018, 3, 48.00);
SAVEPOINT after_book2;

-- 2. Wrong 3rd insert (bad draft / would fail duplicate isbn if '978-0201616224' is reused):
-- INSERT INTO books (title, isbn, published_year, author_id, price)
-- VALUES ('Duplicate ISBN Book', '978-0201616224', 2024, 3, 30.00);
-- -> ERROR 1062 (23000): Duplicate entry '978-0201616224' for key 'books.isbn'
INSERT INTO books (title, isbn, published_year, author_id, price)
VALUES ('Mistyped Third Book', '978-0000000999', 2024, 3, 999.00);

-- Undo ONLY the 3rd attempt back to after_book2; books 1 and 2 stay staged
ROLLBACK TO SAVEPOINT after_book2;

-- 3. Retry corrected 3rd insert, COMMIT, and confirm all three exist
INSERT INTO books (title, isbn, published_year, author_id, price)
VALUES ('Domain-Driven Design', '978-0321125217', 2003, 3, 55.00);
COMMIT;

SELECT id, title, isbn, price
FROM books
WHERE isbn IN ('978-0321127426', '978-0134757599', '978-0321125217')
ORDER BY id;

-- Stretch: two layered savepoints; rolling back to the FIRST discards work after both
START TRANSACTION;
INSERT INTO books (title, isbn, published_year, author_id, price)
VALUES ('Before First SP', '978-0000000801', 2020, 1, 20.00);
SAVEPOINT sp_first;

INSERT INTO books (title, isbn, published_year, author_id, price)
VALUES ('After First SP', '978-0000000802', 2021, 1, 22.00);
SAVEPOINT sp_second;

INSERT INTO books (title, isbn, published_year, author_id, price)
VALUES ('After Second SP', '978-0000000803', 2022, 1, 24.00);

ROLLBACK TO SAVEPOINT sp_first;
SELECT title FROM books WHERE isbn LIKE '978-000000080%';
-- Only 'Before First SP' remains staged; both 'After First SP' and 'After Second SP' are undone.
ROLLBACK;

-- Reflection:
-- ROLLBACK ends the whole transaction and discards every change since START TRANSACTION,
-- whereas ROLLBACK TO SAVEPOINT keeps the transaction open and preserves all inserts,
-- updates, and earlier savepoints created before that named checkpoint.
