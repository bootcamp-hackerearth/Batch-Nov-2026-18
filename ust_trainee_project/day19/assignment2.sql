-- SETUP - fresh database and the authors table
DROP DATABASE IF EXISTS library_practice;
CREATE DATABASE library_practice;

USE library_practice;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    country VARCHAR(60)
);
INSERT INTO authors (name, country) VALUES ('George Orwell', 'United Kingdom'), ('Chinua Achebe', 'Nigeria');



-- recreate books with all four constraint types:
DROP TABLE IF EXISTS books;

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'unrated'
);

INSERT INTO books (title, published_year, isbn, author_id, status)
VALUES ('1984', 1949, '9780451524935', 1, 'read');




-- FOUR inserts, each breaking exactly ONE rule
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Animal Farm', 1945, '9780451524935', 1);
-- ERROR 1062 (23000): Duplicate entry '9780451524935' for key 'books.isbn'

-- missing title
INSERT INTO books (title, published_year, isbn, author_id)
VALUES (NULL, 1945, '9780451526342', 1);
-- ERROR 1048 (23000): Column 'title' cannot be null

-- published_year = 1200
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Old Book', 1200, '9780000000001', 1);
-- ERROR 3819 (HY000): Check constraint 'books_chk_1' is violated.

-- published_year is NULL  -> the NOT NULL constraint on published_year fired
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('No Year Book', NULL, '9780000000002', 1);
-- ERROR 1048 (23000): Column 'published_year' cannot be null





-- one fully valid row that OMITS status; status should become the DEFAULT
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Things Fall Apart', 1958, '9780385474542', 2);

SELECT id, title, published_year, status FROM books;
-- Output:
-- +----+-------------------+----------------+---------+
-- | id | title             | published_year | status  |
-- +----+-------------------+----------------+---------+
-- |  1 | 1984              |           1949 | read    |
-- |  3 | Things Fall Apart |           1958 | unrated |
-- +----+-------------------+----------------+---------+
