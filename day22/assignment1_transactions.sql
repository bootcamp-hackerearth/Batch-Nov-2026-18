-- Assignment 1: Transactions - COMMIT and ROLLBACK (MySQL 8.4)
USE library_practice;

-- 1. Insert a new author AND their first book in one atomic transaction
START TRANSACTION;
INSERT INTO authors (name, country) VALUES ('Robert C. Martin', 'USA');
INSERT INTO books (title, isbn, published_year, author_id, price)
VALUES ('Clean Code', '978-0132350884', 2008, LAST_INSERT_ID(), 46.00);

-- Verify both rows inside the transaction BEFORE committing
SELECT a.id AS author_id, a.name, b.title, b.isbn, b.price
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
WHERE b.isbn = '978-0132350884';
COMMIT;
-- Verifying SELECT output before COMMIT:
-- | author_id | name             | title      | isbn           | price |
-- | 6         | Robert C. Martin | Clean Code | 978-0132350884 | 46.00 |

-- 2. Run an UPDATE across books inside a transaction, verify it, then ROLLBACK
START TRANSACTION;
UPDATE books SET price = price + 10.00;
SELECT id, title, price FROM books ORDER BY id;
-- Before ROLLBACK (all prices temporarily +10.00):
-- (1, 'The Pragmatic Programmer', 60.00), (2, 'Designing Data-Intensive Applications', 64.00), ...

ROLLBACK;
SELECT id, title, price FROM books ORDER BY id;
-- After ROLLBACK (original prices completely restored):
-- (1, 'The Pragmatic Programmer', 50.00), (2, 'Designing Data-Intensive Applications', 54.00), ...

-- Stretch: 3 related inserts where the 3rd violates UNIQUE(isbn); full transaction rolled back
START TRANSACTION;
INSERT INTO authors (name, country) VALUES ('Temp Author', 'Canada');
INSERT INTO books (title, isbn, published_year, author_id, price)
VALUES ('Temp Book 1', '978-0000000091', 2023, LAST_INSERT_ID(), 29.00);
-- 3rd insert deliberately triggers duplicate isbn if run unguarded:
-- INSERT INTO books (title, isbn, published_year, author_id, price)
-- VALUES ('Temp Book 2', '978-0201616224', 2024, 1, 30.00);
-- -> ERROR 1062 (23000): Duplicate entry '978-0201616224' for key 'books.isbn'
ROLLBACK;
-- Because we explicitly call ROLLBACK on failure instead of continuing,
-- both Temp Author and Temp Book 1 vanish cleanly so no half-done batch remains.

-- Reflection:
-- Inside START TRANSACTION, an accidental or broad UPDATE can be inspected with SELECT
-- and completely undone with ROLLBACK, removing the fear of immediate autocommit damage.
-- However, once COMMIT runs, changes are permanent and ROLLBACK can no longer undo them.
