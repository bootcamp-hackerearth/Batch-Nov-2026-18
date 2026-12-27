
USE library_practice;

DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60) NOT NULL
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn CHAR(13) NOT NULL UNIQUE,
    status VARCHAR(20) NOT NULL DEFAULT 'unrated',
    price DECIMAL(5,2) NOT NULL,
    author_id INT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);

INSERT INTO authors (name, country) VALUES
    ('Chimamanda Ngozi Adichie', 'Nigeria'),
    ('Haruki Murakami', 'Japan'),
    ('Brandon Sanderson', 'USA');

INSERT INTO books (title, published_year, isbn, price, author_id) VALUES
    ('Half of a Yellow Sun',     2006, '9780007200283', 12.99, 1),
    ('Americanah',               2013, '9780307271082', 14.99, 1),
    ('Norwegian Wood',           1987, '9780375704024', 11.50, 2),
    ('Tress of the Emerald Sea', 2023, '9781250899668', 22.99, 3),
    ('The Lost Metal',           2022, '9780765377085', 19.99, 3);

-- ===========================================================================
-- Task 1: UPDATE with the safety habit - SELECT first, every time.
-- Three updates; six queries (before + after) plus their outputs.
-- ===========================================================================

-- ----------------------------------------------------------------
-- 1a. Single-row price change (id = 5)
-- ----------------------------------------------------------------
-- SELECT before (confirm the target row and its current price):
SELECT id, title, published_year, price FROM books WHERE id = 5;
-- +----+------------------+----------------+-------+
-- | id | title            | published_year | price |
-- +----+------------------+----------------+-------+
-- |  5 | The Lost Metal   |           2022 | 19.99 |
-- +----+------------------+----------------+-------+

UPDATE books SET price = 17.99 WHERE id = 5;
-- Query OK, 1 row affected

-- SELECT after (confirm only that row changed):
SELECT id, title, published_year, price FROM books WHERE id = 5;
-- +----+------------------+----------------+-------+
-- | id | title            | published_year | price |
-- +----+------------------+----------------+-------+
-- |  5 | The Lost Metal   |           2022 | 17.99 |
-- +----+------------------+----------------+-------+

-- ----------------------------------------------------------------
-- 1b. Multi-column update on one row (id = 1: price AND status)
-- ----------------------------------------------------------------
-- SELECT before:
SELECT id, title, published_year, price, status FROM books WHERE id = 1;
-- +----+----------------------+----------------+-------+---------+
-- | id | title                | published_year | price | status  |
-- +----+----------------------+----------------+-------+---------+
-- |  1 | Half of a Yellow Sun |           2006 | 12.99 | unrated |
-- +----+----------------------+----------------+-------+---------+

UPDATE books
SET price = 13.99, status = 'favourite'
WHERE id = 1;
-- Query OK, 1 row affected

-- SELECT after:
SELECT id, title, published_year, price, status FROM books WHERE id = 1;
-- +----+----------------------+----------------+-------+----------+
-- | id | title                | published_year | price | status   |
-- +----+----------------------+----------------+-------+----------+
-- |  1 | Half of a Yellow Sun |           2006 | 13.99 | favourite|
-- +----+----------------------+----------------+-------+----------+

-- ----------------------------------------------------------------
-- 1c. Batch update affecting several rows via WHERE (5% off recent books)
-- ----------------------------------------------------------------
-- SELECT before (confirm the whole affected set):
SELECT id, title, published_year, price FROM books WHERE published_year >= 2020;
-- +----+--------------------------+----------------+-------+
-- | id | title                    | published_year | price |
-- +----+--------------------------+----------------+-------+
-- |  4 | Tress of the Emerald Sea |           2023 | 22.99 |
-- |  5 | The Lost Metal           |           2022 | 17.99 |
-- +----+--------------------------+----------------+-------+

UPDATE books
SET price = ROUND(price * 0.95, 2)
WHERE published_year >= 2020;
-- Query OK, 2 rows affected

-- SELECT after:
SELECT id, title, published_year, price FROM books WHERE published_year >= 2020;
-- +----+--------------------------+----------------+-------+
-- | id | title                    | published_year | price |
-- +----+--------------------------+----------------+-------+
-- |  4 | Tress of the Emerald Sea |           2023 | 21.84 |
-- |  5 | The Lost Metal           |           2022 | 17.09 |
-- +----+--------------------------+----------------+-------+

-- ----------------------------------------------------------------
-- 1d. Cautionary practice: UPDATE with NO WHERE on a COPY table only.
-- NEVER run an unguarded UPDATE on the real table - there is no undo.
-- ----------------------------------------------------------------
CREATE TABLE books_practice LIKE books;
INSERT INTO books_practice SELECT * FROM books;

-- Simulating a missed WHERE clause (the copy is safe to wreck):
UPDATE books_practice SET price = 0.01;
-- Query OK, 5 rows affected   <-- every row in the copy, not just one

SELECT id, title, price FROM books_practice;
-- +----+--------------------------+-------+
-- | id | title                    | price |
-- +----+--------------------------+-------+
-- |  1 | Half of a Yellow Sun     |  0.01 |
-- |  2 | Americanah               |  0.01 |
-- |  3 | Norwegian Wood           |  0.01 |
-- |  4 | Tress of the Emerald Sea |  0.01 |
-- |  5 | The Lost Metal           |  0.01 |
-- +----+--------------------------+-------+

-- Cautionary note: the real books table was untouched, but had this run on
-- production data all 5 prices would be gone with no undo available. This is
-- exactly why the WHERE clause must be confirmed before every UPDATE.

DROP TABLE books_practice;

-- ===========================================================================
-- Task 2: DELETE and foreign keys
-- ===========================================================================

-- ----------------------------------------------------------------
-- 2a. SELECT-then-DELETE a small set (ids 3 and 4)
-- ----------------------------------------------------------------
-- SELECT before (confirm exactly the rows that will be removed):
SELECT id, title FROM books WHERE id IN (3, 4);
-- +----+--------------------------+
-- | id | title                    |
-- +----+--------------------------+
-- |  3 | Norwegian Wood           |
-- |  4 | Tress of the Emerald Sea |
-- +----+--------------------------+

DELETE FROM books WHERE id IN (3, 4);
-- Query OK, 2 rows affected

-- SELECT after (confirm only those two are gone):
SELECT id, title, published_year, price FROM books;
-- +----+----------------------+----------------+-------+
-- | id | title                | published_year | price |
-- +----+----------------------+----------------+-------+
-- |  1 | Half of a Yellow Sun |           2006 | 13.99 |
-- |  2 | Americanah           |           2013 | 14.99 |
-- |  5 | The Lost Metal       |           2022 | 17.09 |
-- +----+----------------------+----------------+-------+

-- ----------------------------------------------------------------
-- 2b. Attempt to DELETE a parent row that still has books.
--     books.author_id -> authors.id has ON DELETE RESTRICT (Day 19).
-- ----------------------------------------------------------------
SELECT id, name FROM authors WHERE id = 1;
-- +----+--------------------------+
-- | id | name                     |
-- +----+--------------------------+
-- |  1 | Chimamanda Ngozi Adichie |
-- +----+--------------------------+

-- This parent owns books 1 and 2, so the DELETE must be BLOCKED:
DELETE FROM authors WHERE id = 1;
-- ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key
-- constraint fails (`library_practice`.`books`, CONSTRAINT `books_ibfk_1`
-- FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)

-- Confirm nothing actually happened to the child rows:
SELECT id, title, author_id FROM books;
-- +----+----------------------+-----------+
-- | id | title                | author_id |
-- +----+----------------------+-----------+
-- |  1 | Half of a Yellow Sun |         1 |
-- |  2 | Americanah           |         1 |
-- |  5 | The Lost Metal       |         3 |
-- +----+----------------------+-----------+

-- Author 1 still exists:
SELECT id, name FROM authors;
-- +----+--------------------------+
-- | id | name                     |
-- +----+--------------------------+
-- |  1 | Chimamanda Ngozi Adichie |
-- |  2 | Haruki Murakami          |
-- |  3 | Brandon Sanderson        |
-- +----+--------------------------+
