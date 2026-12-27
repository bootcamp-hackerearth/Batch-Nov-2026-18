
USE library_practice;

-- Recreate the Day 19 authors/books schema so this script is self-contained.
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
    author_id INT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);

-- ===========================================================================
-- Task 1a: three authors, individually
-- ===========================================================================
INSERT INTO authors (name, country) VALUES ('Chimamanda Ngozi Adichie', 'Nigeria');
INSERT INTO authors (name, country) VALUES ('Haruki Murakami', 'Japan');
INSERT INTO authors (name, country) VALUES ('Brandon Sanderson', 'USA');

-- ===========================================================================
-- Task 1b: five books in ONE multi-row statement
-- ===========================================================================
INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Half of a Yellow Sun',     2006, '9780007200283', 1),
    ('Americanah',               2013, '9780307271082', 1),
    ('Norwegian Wood',           1987, '9780375704024', 2),
    ('Tress of the Emerald Sea', 2023, '9781250899668', 3),
    ('The Lost Metal',           2022, '9780765377085', 3);

-- ===========================================================================
-- Task 2: three SELECT queries
-- ===========================================================================

-- 2a. ALL columns explicitly named (not *)

SELECT id, title, published_year, isbn, author_id FROM books;

-- Expected:
-- +----+--------------------------+----------------+---------------+-----------+
-- | id | title                    | published_year | isbn          | author_id |
-- +----+--------------------------+----------------+---------------+-----------+
-- | 1  | Half of a Yellow Sun     | 2006           | 9780007200283 | 1         |
-- | 2  | Americanah               | 2013           | 9780307271082 | 1         |
-- | 3  | Norwegian Wood           | 1987           | 9780375704024 | 2         |
-- | 4  | Tress of the Emerald Sea | 2023           | 9781250899668 | 3         |
-- | 5  | The Lost Metal           | 2022           | 9780765377085 | 3         |
-- +----+--------------------------+----------------+---------------+-----------+

-- 2b. Computed / aliased column: is_recent = published after 2020
SELECT
    title,
    published_year,
    published_year > 2020 AS is_recent
FROM books;

-- Expected (1 = true, 0 = false in MySQL):
-- +--------------------------+----------------+-----------+
-- | title                    | published_year | is_recent |
-- +--------------------------+----------------+-----------+
-- | Half of a Yellow Sun     | 2006           | 0         |
-- | Americanah               | 2013           | 0         |
-- | Norwegian Wood           | 1987           | 0         |
-- | Tress of the Emerald Sea | 2023           | 1         |
-- | The Lost Metal           | 2022           | 1         |
-- +--------------------------+----------------+-----------+

-- 2c. DISTINCT on a column with repeated values
SELECT DISTINCT author_id FROM books;

-- Expected: one row per distinct author, duplicates collapsed
-- +-----------+
-- | author_id |
-- +-----------+
-- | 1         |
-- | 2         |
-- | 3         |
-- +-----------+

-- ===========================================================================
-- Task 3: books_shortlist via INSERT ... SELECT
-- ===========================================================================

-- Copy the structure of books; no data is copied yet.
CREATE TABLE books_shortlist LIKE books;

-- Populate with books published after 2020, keeping only the shortlist fields.
INSERT INTO books_shortlist (title, published_year, isbn, author_id)
SELECT title, published_year, isbn, author_id
FROM books
WHERE published_year > 2020;

-- Expected: Query OK, 2 rows affected

SELECT id, title, published_year, isbn, author_id FROM books_shortlist;

-- Expected:
-- +----+--------------------------+----------------+---------------+-----------+
-- | id | title                    | published_year | isbn          | author_id |
-- +----+--------------------------+----------------+---------------+-----------+
-- | 1  | Tress of the Emerald Sea | 2023           | 9781250899668 | 3         |
-- | 2  | The Lost Metal           | 2022           | 9780765377085 | 3         |
-- +----+--------------------------+----------------+---------------+-----------+
