
USE library_practice;

-- Recreate the schema so this script is self-contained.
-- books.price is added here because the Task 2 example needs a numeric column
-- to change across several rows.
DROP TABLE IF EXISTS reviews;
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
    published_year INT NOT NULL,
    isbn CHAR(13) NOT NULL UNIQUE,
    price DECIMAL(6,2) NOT NULL,
    author_id INT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);

CREATE TABLE reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    rating INT NOT NULL,
    FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE
);

INSERT INTO authors (name, country) VALUES
    ('Chimamanda Ngozi Adichie', 'Nigeria'),
    ('Haruki Murakami', 'Japan'),
    ('Brandon Sanderson', 'USA');

INSERT INTO books (title, published_year, isbn, price, author_id) VALUES
    ('Half of a Yellow Sun',     2006, '9780007200283', 12.99, 1),
    ('Americanah',               2013, '9780307271082', 14.50, 1),
    ('Norwegian Wood',           1987, '9780375704024', 10.00, 2),
    ('Tress of the Emerald Sea', 2023, '9781250899668', 18.00, 3),
    ('The Lost Metal',           2022, '9780765377085', 16.50, 3);

INSERT INTO reviews (book_id, rating) VALUES
    (1, 5), (1, 4), (3, 5), (3, 3), (4, 4), (5, 2);

-- Both tasks need a transactional engine: InnoDB (the MySQL 8 default) supports
-- COMMIT/ROLLBACK; MyISAM would silently ignore the rollback.
SELECT ENGINE
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'library_practice' AND TABLE_NAME = 'books';

-- ===========================================================================
-- Task 1: one transaction inserting an author AND their first book
-- ===========================================================================
-- The two INSERTs are one logical unit: an author without their book, or a
-- book pointing at an author that was never created, would both be broken
-- data. START TRANSACTION turns off autocommit for this block until COMMIT.

START TRANSACTION;

INSERT INTO authors (name, country)
VALUES ('Octavia E. Butler', 'USA');

-- Capture the generated PK before it is lost to the next statement.
SET @new_author_id = LAST_INSERT_ID();

INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('Kindred', 1979, '9780807083697', 13.95, @new_author_id);

-- Verify BOTH rows from inside the open transaction, before committing.
SELECT id, name, country
FROM authors
WHERE id = @new_author_id;

SELECT id, title, published_year, price, author_id
FROM books
WHERE author_id = @new_author_id;

-- Verifying SELECT output (before COMMIT):
-- +----+------------------+---------+
-- | id | name             | country |
-- +----+------------------+---------+
-- |  4 | Octavia E. Butler | USA     |
-- +----+------------------+---------+
--
-- +----+---------+----------------+---------------+-------+-----------+
-- | id | title   | published_year | isbn          | price | author_id |
-- +----+---------+----------------+---------------+-------+-----------+
-- |  6 | Kindred |           1979 | 9780807083697 | 13.95 |         4 |
-- +----+---------+----------------+---------------+-------+-----------+
--
-- (ids 4 and 6 assume this fresh setup: 3 authors and 5 books already exist.)

-- Both rows look right, so make the change permanent.
COMMIT;

-- Post-commit check: the rows are still there after the transaction ended.
SELECT id, name FROM authors WHERE id = @new_author_id;   -- Octavia E. Butler
SELECT id, title FROM books  WHERE id = 6;                -- Kindred

-- ===========================================================================
-- Task 2: UPDATE several rows, verify inside the transaction, then ROLLBACK
-- ===========================================================================
-- Scenario: a 10% price rise for every book by Adichie or Sanderson (4 rows).
-- Murakami's "Norwegian Wood" is deliberately outside the WHERE clause so it
-- stays unchanged and proves only the targeted rows were affected.

-- BEFORE-ROLLBACK state (original prices), for comparison:
-- +----+--------------------------+-------+
-- | id | title                    | price |
-- +----+--------------------------+-------+
-- |  1 | Half of a Yellow Sun     | 12.99 |
-- |  2 | Americanah               | 14.50 |
-- |  3 | Norwegian Wood           | 10.00 |
-- |  4 | Tress of the Emerald Sea | 18.00 |
-- |  5 | The Lost Metal           | 16.50 |
-- |  6 | Kindred                  | 13.95 |
-- +----+--------------------------+-------+

START TRANSACTION;

UPDATE books
SET price = ROUND(price * 1.10, 2)
WHERE author_id IN (1, 3);

-- Verify the change from INSIDE the transaction (not yet committed).
SELECT id, title, price, author_id
FROM books
ORDER BY id;

-- Inside-transaction SELECT (before ROLLBACK) - 4 rows changed, 2 untouched:
-- +----+--------------------------+-------+-----------+
-- | id | title                    | price | author_id |
-- +----+--------------------------+-------+-----------+
-- |  1 | Half of a Yellow Sun     | 14.29 |         1 |
-- |  2 | Americanah               | 15.95 |         1 |
-- |  3 | Norwegian Wood           | 10.00 |         2 |
-- |  4 | Tress of the Emerald Sea | 19.80 |         3 |
-- |  5 | The Lost Metal           | 18.15 |         3 |
-- |  6 | Kindred                  | 13.95 |         4 |
-- +----+--------------------------+-------+-----------+
-- Updated: 1 (12.99*1.10 = 14.289 -> 14.29), 2 (14.50*1.10 = 15.95),
--          4 (18.00*1.10 = 19.80), 5 (16.50*1.10 = 18.15).
-- Unchanged: 3 (Murakami, not in WHERE) and 6 (Butler, not in WHERE).

-- Decide the price rise was a mistake: undo the whole UPDATE.
ROLLBACK;

-- AFTER-ROLLBACK state - the original prices are back:
SELECT id, title, price, author_id
FROM books
ORDER BY id;

-- After-rollback SELECT:
-- +----+--------------------------+-------+-----------+
-- | id | title                    | price | author_id |
-- +----+--------------------------+-------+-----------+
-- |  1 | Half of a Yellow Sun     | 12.99 |         1 |
-- |  2 | Americanah               | 14.50 |         1 |
-- |  3 | Norwegian Wood           | 10.00 |         2 |
-- |  4 | Tress of the Emerald Sea | 18.00 |         3 |
-- |  5 | The Lost Metal           | 16.50 |         3 |
-- |  6 | Kindred                  | 13.95 |         4 |
-- +----+--------------------------+-------+-----------+

-- The rollback proves the data was restored:
--   before-rollback: 14.29, 15.95, 10.00, 19.80, 18.15, 13.95
--   after-rollback:  12.99, 14.50, 10.00, 18.00, 16.50, 13.95
-- Task 1's committed rows are STILL present (Kindred, id 6) - ROLLBACK only
-- undoes work done since the most recent START TRANSACTION; once COMMITted,
-- a change cannot be rolled back.

-- ===========================================================================
-- Notes
-- ===========================================================================
-- * START TRANSACTION suspends autocommit only for the statements until the
--   next COMMIT or ROLLBACK. Leaving the session open without either keeps
--   the changes uncommitted (and holding locks) until you finish or disconnect.
-- * DDL is not transactional in MySQL: CREATE/DROP/ALTER cause an implicit
--   COMMIT, so schema changes must never be mixed into a transaction block
--   like these. The DROP/CREATE statements at the top of the file are outside
--   both transactions for exactly that reason.
-- * An error inside a transaction does not undo earlier statements by itself;
--   you still have to ROLLBACK explicitly (or handle it in application code),
--   which is why verifying with SELECT before COMMIT is a useful habit.
