-- Assignment 1: CREATE TABLE and Data Types (MySQL 8.4)
CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,     -- Bounded length: author names fit well under 100 chars and allow indexing.
    country VARCHAR(80) NOT NULL
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) NOT NULL,       -- Bounded string: ISBN-13 with hyphens fits in 20 chars; keeps numbers non-arithmetic.
    author_id INT NOT NULL,          -- Foreign key added in Assignment 3.
    rating DECIMAL(4,2) NULL         -- Stretch: exact rating out of 10.00 (e.g. 8.75); FLOAT loses precision via binary rounding.
);

DESCRIBE authors;
DESCRIBE books;
-- DESCRIBE summary (MySQL 8.4):
--   authors: id (int, PRI, auto_increment), name (varchar(100), NO), country (varchar(80), NO)
--   books:   id (int, PRI, auto_increment), title (varchar(200), NO), published_year (int, NO),
--            isbn (varchar(20), NO), author_id (int, NO), rating (decimal(4,2), YES)

INSERT INTO authors (name, country) VALUES
    ('Martin Kleppmann', 'UK'),
    ('Luciano Ramalho', 'Brazil');

INSERT INTO books (title, published_year, isbn, author_id, rating) VALUES
    ('Designing Data-Intensive Applications', 2017, '978-1449373320', 1, 9.50),
    ('Fluent Python', 2022, '978-1492056355', 2, 8.75),
    ('Effective Python', 2019, '978-0134853987', 1, NULL);

SELECT * FROM authors;
SELECT * FROM books;

-- Reflection (VARCHAR limit):
-- In MySQL strict mode (default in 8.4), inserting a string longer than n fails with:
-- ERROR 1406 (22001): Data too long for column '...'. Python str has no max-length bound by default.

