
USE library_practice;

-- Recreate the Day 19/20 schema (plus reviews) so this script is self-contained.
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

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Half of a Yellow Sun',     2006, '9780007200283', 1),
    ('Americanah',               2013, '9780307271082', 1),
    ('Norwegian Wood',           1987, '9780375704024', 2),
    ('Tress of the Emerald Sea', 2023, '9781250899668', 3),
    ('The Lost Metal',           2022, '9780765377085', 3);

-- Some books are reviewed more than once, some not at all.
-- Book 2 (Americanah) deliberately has no reviews.
INSERT INTO reviews (book_id, rating) VALUES
    (1, 5),
    (1, 4),
    (3, 5),
    (3, 3),
    (4, 4),
    (5, 2);

-- ===========================================================================
-- Task 1: two-table INNER JOIN - each book's title with its author's name
-- ===========================================================================
-- INNER JOIN keeps only rows that match on BOTH sides. Here every book has a
-- non-null author_id pointing at a real author, so all 5 books survive.

SELECT
    b.title AS book_title,
    a.name  AS author_name
FROM books AS b
INNER JOIN authors AS a ON b.author_id = a.id
ORDER BY a.name, b.title;

-- Expected: 5 rows (one per book, no duplication)
-- +--------------------------+---------------------------+
-- | book_title               | author_name               |
-- +--------------------------+---------------------------+
-- | Americanah               | Chimamanda Ngozi Adichie  |
-- | Half of a Yellow Sun     | Chimamanda Ngozi Adichie  |
-- | Norwegian Wood           | Haruki Murakami           |
-- | The Lost Metal           | Brandon Sanderson         |
-- | Tress of the Emerald Sea | Brandon Sanderson         |
-- +--------------------------+---------------------------+

-- ===========================================================================
-- Task 2: three-table INNER JOIN - authors -> books -> reviews
-- ===========================================================================
-- Each table is joined on its own foreign key to the table before it:
--   authors.id  <- books.author_id
--   books.id    <- reviews.book_id
-- Because it is an INNER JOIN, a book with no reviews produces no row, and a
-- book with N reviews produces N rows (one per review).

SELECT
    a.name   AS author_name,
    b.title  AS book_title,
    r.rating AS review_rating
FROM authors AS a
INNER JOIN books AS b   ON b.author_id = a.id
INNER JOIN reviews AS r ON r.book_id   = b.id
ORDER BY a.name, b.title, r.id;

-- Expected: 6 rows - exactly one per review row
-- +--------------------------+--------------------------+---------------+
-- | author_name              | book_title               | review_rating |
-- +--------------------------+--------------------------+---------------+
-- | Chimamanda Ngozi Adichie | Half of a Yellow Sun     | 5             |
-- | Chimamanda Ngozi Adichie | Half of a Yellow Sun     | 4             |
-- | Haruki Murakami          | Norwegian Wood           | 5             |
-- | Haruki Murakami          | Norwegian Wood           | 3             |
-- | Brandon Sanderson        | The Lost Metal           | 2             |
-- | Brandon Sanderson        | Tress of the Emerald Sea | 4             |
-- +--------------------------+--------------------------+---------------+
-- Note: "Americanah" (book 2) is missing - it has no reviews.

-- ===========================================================================
-- Task 3: row count of the 3-table join vs COUNT(*) FROM books
-- ===========================================================================

SELECT COUNT(*) AS joined_row_count
FROM authors AS a
INNER JOIN books AS b   ON b.author_id = a.id
INNER JOIN reviews AS r ON r.book_id   = b.id;
-- Expected: 6

SELECT COUNT(*) AS total_books FROM books;
-- Expected: 5

-- Explanation of the difference (6 vs 5):
--   The join returns 6 rows while books holds 5, but that does NOT mean the
--   join "found an extra book". The two numbers measure different things:
--
--   * COUNT(*) FROM books counts books: 5.
--   * The 3-table INNER JOIN counts (author, book, review) combinations.
--     Its row count equals the number of reviews that attach to a book that
--     attaches to an author - here all 6 reviews qualify.
--
--   Two effects cancel out in this data:
--     - Fan-out: books 1 and 3 each have two reviews, so each appears twice
--       (+1 row each = +2).
--     - Drop-out: book 2 has no review, so INNER JOIN removes it (-1 row).
--     Net: 5 - 1 + 2 = 6.
--
--   The equality/near-equality is a coincidence of this sample data, not a
--   rule. Duplicate extra reviews and unreviewed books are independent, so the
--   join can be far above or far below the book count. That is why a plain
--   COUNT(*) on a joined result can never be read as "number of books"; count
--   a DISTINCT key or a single table when you want an entity count.

-- Diagnostic (not part of the required INNER JOIN): per-book review counts,
-- showing where the missing/extra rows come from.
SELECT
    b.id,
    b.title,
    COUNT(r.id) AS review_count
FROM books AS b
LEFT JOIN reviews AS r ON r.book_id = b.id
GROUP BY b.id, b.title
ORDER BY b.id;

-- Expected:
-- +----+--------------------------+--------------+
-- | id | title                    | review_count |
-- +----+--------------------------+--------------+
-- | 1  | Half of a Yellow Sun     | 2            |
-- | 2  | Americanah               | 0            |
-- | 3  | Norwegian Wood           | 2            |
-- | 4  | Tress of the Emerald Sea | 1            |
-- | 5  | The Lost Metal           | 1            |
-- +----+--------------------------+--------------+
-- Sum of review_count = 6 = joined_row_count; number of rows = 5 = total books.

-- To get one row per book while still seeing review data, count DISTINCT:
SELECT COUNT(DISTINCT b.id) AS distinct_books_in_join
FROM authors AS a
INNER JOIN books AS b   ON b.author_id = a.id
INNER JOIN reviews AS r ON r.book_id   = b.id;
-- Expected: 4 (book 2 has no review, so it cannot appear in an inner join)
