
USE library_practice;

-- Recreate the schema so this script is self-contained.
-- books.isbn is UNIQUE - that constraint is what Task 2 makes fail on purpose.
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

-- ===========================================================================
-- Task 1: open a transaction, insert three books one at a time, SAVEPOINT
--         after each successful insert
-- ===========================================================================
-- A SAVEPOINT is a named marker inside a transaction. ROLLBACK TO SAVEPOINT
-- rewinds to that marker only - the transaction stays open and the work done
-- before the marker survives. That lets us keep the two good inserts and redo
-- only the failed third one, instead of throwing away the whole transaction.
--
-- The books are inserted one at a time (separate INSERT statements, not one
-- multi-row INSERT) because the plan needs a recoverable point after each
-- individual success.

START TRANSACTION;

-- Book 1 of 3: succeeds
INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('Purple Hibiscus', 2003, '9781616202415', 11.50, 1);
SAVEPOINT sp_after_book1;

-- Book 2 of 3: succeeds
INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('Kafka on the Shore', 2002, '9781400079278', 13.25, 2);
SAVEPOINT sp_after_book2;

-- ===========================================================================
-- Task 2: the third insert fails on the UNIQUE isbn constraint, then recover
--         to the savepoint after book 2
-- ===========================================================================
-- Deliberate mistake: '9781400079278' is book 2's ISBN, so this INSERT
-- violates the UNIQUE constraint on books.isbn and is rejected by MySQL.

INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('Mistborn: The Final Empire', 2006, '9781400079278', 12.75, 3);

-- Expected error from MySQL:
-- ERROR 1062 (23000): Duplicate entry '9781400079278' for key 'books.isbn'

-- In MySQL a failed statement does not poison the transaction the way it does
-- in some other databases - the transaction is still open and usable. Even so,
-- recovering to the savepoint makes the intent explicit and also discards any
-- earlier changes made after that marker if the script grows.

ROLLBACK TO SAVEPOINT sp_after_book2;

-- The transaction is STILL open (ROLLBACK TO SAVEPOINT is not ROLLBACK), and
-- books 1 and 2 must still be present while the failed book 3 is absent.
SELECT id, title, published_year, isbn, author_id
FROM books
WHERE isbn IN ('9781616202415', '9781400079278', '9780765311788')
ORDER BY id;

-- Expected after ROLLBACK TO SAVEPOINT sp_after_book2: 2 rows, 0 for Mistborn
-- +----+---------------------+----------------+---------------+-----------+
-- | id | title               | published_year | isbn          | author_id |
-- +----+---------------------+----------------+---------------+-----------+
-- |  6 | Purple Hibiscus     |           2003 | 9781616202415 |         1 |
-- |  7 | Kafka on the Shore  |           2002 | 9781400079278 |         2 |
-- +----+---------------------+----------------+---------------+-----------+
-- (ids 6 and 7 assume this fresh setup, where 5 books already exist.)

-- ===========================================================================
-- Task 3: retry the corrected third insert and COMMIT
-- ===========================================================================
-- Same book, now with its own unused ISBN. The failed attempt never got
-- committed (and was rolled back to the savepoint), so retrying is safe.

INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('Mistborn: The Final Empire', 2006, '9780765311788', 12.75, 3);
SAVEPOINT sp_after_book3;   -- optional marker after the retry succeeded

-- Pre-commit check inside the same transaction: all three new books present.
SELECT id, title, published_year, isbn, author_id
FROM books
WHERE isbn IN ('9781616202415', '9781400079278', '9780765311788')
ORDER BY id;

COMMIT;

-- Final confirmation AFTER COMMIT - the three new books are permanently stored.
SELECT id, title, published_year, isbn, author_id
FROM books
WHERE isbn IN ('9781616202415', '9781400079278', '9780765311788')
ORDER BY id;

-- Expected (pre-commit and post-commit output are identical):
-- +----+-----------------------------+----------------+---------------+-----------+
-- | id | title                       | published_year | isbn          | author_id |
-- +----+-----------------------------+----------------+---------------+-----------+
-- |  6 | Purple Hibiscus             |           2003 | 9781616202415 |         1 |
-- |  7 | Kafka on the Shore          |           2002 | 9781400079278 |         2 |
-- |  9 | Mistborn: The Final Empire  |           2006 | 9780765311788 |         3 |
-- +----+-----------------------------+----------------+---------------+-----------+
--
-- Why id 9 and not id 8: InnoDB allocates the auto-increment value for the
-- failed INSERT too, so id 8 is burned and never reused. The gap is normal
-- and harmless - auto-increment ids are only guaranteed unique, not gapless.

-- Whole-table view as a final sanity check: 5 original + 3 new = 8 books.
SELECT COUNT(*) AS total_books FROM books;
-- Expected: 8

-- ===========================================================================
-- Notes
-- ===========================================================================
-- * SAVEPOINTs are scoped to the current transaction. ROLLBACK TO SAVEPOINT
--   removes every savepoint created AFTER the named one; the named savepoint
--   itself remains until the transaction ends (or RELEASE SAVEPOINT).
-- * ROLLBACK TO SAVEPOINT does not commit anything. Only COMMIT makes the
--   surviving work permanent; a plain ROLLBACK after the recovery would have
--   undone books 1 and 2 as well.
-- * If no SAVEPOINT were used, the only options after the bad third insert
--   would be to ROLLBACK the whole transaction (losing books 1 and 2) or to
--   retry and COMMIT while hoping nothing else had gone wrong.
-- * DDL (CREATE/DROP/ALTER) still causes an implicit commit, so savepoints are
--   only meaningful around DML (INSERT/UPDATE/DELETE).
