
USE library_practice;

DROP TABLE IF EXISTS books;

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn CHAR(13) NOT NULL UNIQUE,
    status VARCHAR(20) NOT NULL DEFAULT 'unrated',
    author_id INT NOT NULL
);

-- Valid row omitting status (confirms DEFAULT 'unrated' and seeds isbn for test 1):
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Half of a Yellow Sun', 2006, '9780007200283', 1);

SELECT * FROM books;

-- Expected SELECT output:
-- +----+----------------------+----------------+---------------+---------+-----------+
-- | id | title                | published_year | isbn          | status  | author_id |
-- +----+----------------------+----------------+---------------+---------+-----------+
-- |  1 | Half of a Yellow Sun |           2006 | 9780007200283 | unrated |         1 |
-- +----+----------------------+----------------+---------------+---------+-----------+

-- Four constraint violations (each violates exactly one constraint;
-- commented out so the script runs cleanly end-to-end):

-- 1. UNIQUE constraint (duplicate isbn):
-- INSERT INTO books (title, published_year, isbn, author_id)
-- VALUES ('Americanah', 2013, '9780007200283', 1);
-- ERROR 1062 (23000): Duplicate entry '9780007200283' for key 'books.isbn'

-- 2. NOT NULL constraint (missing title):
-- INSERT INTO books (published_year, isbn, author_id)
-- VALUES (1987, '9780375704024', 2);
-- ERROR 1364 (HY000): Field 'title' doesn't have a default value

-- 3. CHECK constraint (published_year of 1200, outside 1450..2100):
-- INSERT INTO books (title, published_year, isbn, author_id)
-- VALUES ('Kafka on the Shore', 1200, '9781400079278', 2);
-- ERROR 3819 (HY000): Check constraint 'books_chk_1' is violated.

-- 4. NOT NULL constraint (explicit NULL for status):
-- INSERT INTO books (title, published_year, isbn, status, author_id)
-- VALUES ('Norwegian Wood', 1987, '9780375704024', NULL, 2);
-- ERROR 1048 (23000): Column 'status' cannot be null
