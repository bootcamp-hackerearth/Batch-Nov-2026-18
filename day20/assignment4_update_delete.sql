-- Assignment 4: UPDATE and DELETE Safely (MySQL 8.4)
USE library_practice;
SET SQL_SAFE_UPDATES = 0;  -- Allow batch WHERE demos in MySQL Workbench.

-- Task 1: SELECT before and after each UPDATE
-- 1) Single-row price update
SELECT id, title, price FROM books WHERE id = 1;
UPDATE books SET price = 48.00 WHERE id = 1;
SELECT id, title, price FROM books WHERE id = 1;

-- 2) Multi-column update on one row
SELECT id, title, status, price FROM books WHERE id = 2;
UPDATE books SET status = 'recommended', price = 52.00 WHERE id = 2;
SELECT id, title, status, price FROM books WHERE id = 2;

-- 3) Batch update with WHERE
SELECT id, title, published_year, price FROM books WHERE published_year < 2020;
UPDATE books SET price = price + 2.00 WHERE published_year < 2020;
SELECT id, title, published_year, price FROM books WHERE published_year < 2020;

-- Safe no-WHERE demonstration on a COPY table only (never on real tables!)
DROP TABLE IF EXISTS books_copy;
CREATE TABLE books_copy LIKE books;
INSERT INTO books_copy SELECT * FROM books;
UPDATE books_copy SET status = 'archived';  -- No WHERE: overwrites ALL rows at once!
SELECT id, title, status FROM books_copy;
DROP TABLE books_copy;

-- Task 2: SELECT-then-DELETE + FK protection check
INSERT INTO books (title, isbn, published_year, author_id, price)
VALUES ('Temp Note', '978-9999999999', 2024, 1, 15.00);
SELECT id, title, isbn FROM books WHERE isbn = '978-9999999999';
DELETE FROM books WHERE isbn = '978-9999999999';
SELECT id, title, isbn FROM books WHERE isbn = '978-9999999999';  -- Empty set

-- Deleting a parent author who still has books -> blocked by ON DELETE RESTRICT:
-- DELETE FROM authors WHERE id = 1;
-- -> ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails
SELECT id, title, author_id FROM books WHERE author_id = 1;  -- Books survive safely

-- Stretch: single UPDATE with CASE expression
UPDATE books
SET status = CASE
    WHEN published_year < 2000 THEN 'classic'
    ELSE 'modern'
END;
SELECT id, title, published_year, status FROM books;

SET SQL_SAFE_UPDATES = 1;

-- Reflection (SELECT-first habit):
-- Before running any UPDATE or DELETE, I write the WHERE clause in a SELECT query first, execute it
-- to verify the exact target rows, and only then convert it to UPDATE/DELETE with that same WHERE.
