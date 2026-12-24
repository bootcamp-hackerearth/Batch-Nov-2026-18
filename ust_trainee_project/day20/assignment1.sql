DROP DATABASE IF EXISTS library_practice;
CREATE DATABASE library_practice;

USE library_practice;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60)
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'unrated',
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);

INSERT INTO authors (name, country) VALUES ('Chimamanda Ngozi Adichie', 'Nigeria');
INSERT INTO authors (name, country) VALUES ('Haruki Murakami', 'Japan');
INSERT INTO authors (name, country) VALUES ('Margaret Atwood', 'Canada');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Americanah',                       2013, '9780307455925', 1),
    ('Notes on Grief',                   2021, '9780593318126', 1),
    ('Norwegian Wood',                   1987, '9780375704024', 2),
    ('The City and Its Uncertain Walls', 2023, '9780593536315', 2),
    ('Burning Questions',                2022, '9780593311967', 3);

SELECT id, title, published_year, isbn, author_id FROM books;
-- Output:
-- +----+----------------------------------+----------------+---------------+-----------+
-- | id | title                            | published_year | isbn          | author_id |
-- +----+----------------------------------+----------------+---------------+-----------+
-- |  1 | Americanah                       |           2013 | 9780307455925 |         1 |
-- |  2 | Notes on Grief                   |           2021 | 9780593318126 |         1 |
-- |  3 | Norwegian Wood                   |           1987 | 9780375704024 |         2 |
-- |  4 | The City and Its Uncertain Walls |           2023 | 9780593536315 |         2 |
-- |  5 | Burning Questions                |           2022 | 9780593311967 |         3 |
-- +----+----------------------------------+----------------+---------------+-----------+

SELECT title, published_year, published_year >= 2020 AS is_recent FROM books;
-- Output:
-- +----------------------------------+----------------+-----------+
-- | title                            | published_year | is_recent |
-- +----------------------------------+----------------+-----------+
-- | Americanah                       |           2013 |         0 |
-- | Notes on Grief                   |           2021 |         1 |
-- | Norwegian Wood                   |           1987 |         0 |
-- | The City and Its Uncertain Walls |           2023 |         1 |
-- | Burning Questions                |           2022 |         1 |
-- +----------------------------------+----------------+-----------+

SELECT DISTINCT author_id FROM books;
-- Output:
-- +-----------+
-- | author_id |
-- +-----------+
-- |         1 |
-- |         2 |
-- |         3 |
-- +-----------+

CREATE TABLE books_shortlist LIKE books;

INSERT INTO books_shortlist (id, title, published_year, isbn, author_id, status)
SELECT id, title, published_year, isbn, author_id, status
FROM books
WHERE published_year > 2020;
SELECT ROW_COUNT() AS rows_copied;
-- Output:
-- +-------------+
-- | rows_copied |
-- +-------------+
-- |           3 |
-- +-------------+

SELECT id, title, published_year FROM books_shortlist;
-- Output:
-- +----+----------------------------------+----------------+
-- | id | title                            | published_year |
-- +----+----------------------------------+----------------+
-- |  2 | Notes on Grief                   |           2021 |
-- |  4 | The City and Its Uncertain Walls |           2023 |
-- |  5 | Burning Questions                |           2022 |
-- +----+----------------------------------+----------------+
