
USE library_practice;

-- Recreate the schema so this script is self-contained.
-- Note: reviews.rating is NULLable here on purpose - Task 1 needs a review
-- row that exists but has no rating, to show COUNT(*) vs COUNT(rating).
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
    rating INT NULL,
    FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE
);

INSERT INTO authors (name, country) VALUES
    ('Chimamanda Ngozi Adichie', 'Nigeria'),
    ('Haruki Murakami', 'Japan'),
    ('Brandon Sanderson', 'USA'),
    ('Ursula K. Le Guin', 'USA'),
    ('N. K. Jemisin', 'USA');

-- 6 books: authors 1 and 3 have two each, 2 and 4 have one, 5 has none.
INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Half of a Yellow Sun',       2006, '9780007200283', 1),
    ('Americanah',                 2013, '9780307271082', 1),
    ('Norwegian Wood',             1987, '9780375704024', 2),
    ('Tress of the Emerald Sea',   2023, '9781250899668', 3),
    ('The Lost Metal',             2022, '9780765377085', 3),
    ('The Left Hand of Darkness',  1969, '9780441478125', 4);

-- 8 reviews, 7 of which carry a rating.
-- Review 2 is deliberately NULL-rated: the review exists, the score does not.
INSERT INTO reviews (book_id, rating) VALUES
    (1, 5),
    (2, NULL),   -- NULL rating row for the COUNT(*) vs COUNT(rating) contrast
    (1, 4),
    (3, 5),
    (3, 3),
    (4, 4),
    (5, 2),
    (6, 5);

-- ===========================================================================
-- Task 1: aggregates over the whole table (single-row results)
-- ===========================================================================

-- 1a. Total number of books
SELECT COUNT(*) AS total_books FROM books;
-- Expected: 6

-- 1b. Average rating across all reviews
SELECT AVG(rating) AS avg_rating FROM reviews;
-- Expected: 4.0000
--   AVG ignores NULLs: the 7 non-NULL ratings (5,4,5,3,4,2,5) sum to 28,
--   and 28 / 7 = 4.0000. The NULL-rated review is not counted as a zero.

-- 1c. Earliest and latest publication year, both in one row
SELECT
    MIN(published_year) AS earliest_published,
    MAX(published_year) AS latest_published
FROM books;
-- Expected: earliest_published = 1969, latest_published = 2023

-- 1d. COUNT(*) vs COUNT(rating)
SELECT
    COUNT(*)      AS review_rows,      -- counts rows
    COUNT(rating) AS rated_rows,       -- counts non-NULL ratings
    COUNT(*) - COUNT(rating) AS unrated_rows
FROM reviews;
-- Expected: review_rows = 8, rated_rows = 7, unrated_rows = 1

-- Explanation of the difference:
--   COUNT(*) counts result rows and never looks at column values, so it sees
--   all 8 reviews. COUNT(rating) counts only rows where rating IS NOT NULL,
--   so it skips review 2 and returns 7.
--   The gap (8 - 7 = 1) is the number of rows with a NULL rating - not an
--   error and not a missing row. This is why "how many reviews?" and "how many
--   ratings?" are different questions and need different COUNT expressions.
--   Same rule for MIN/MAX/SUM/AVG/COUNT(DISTINCT ...): NULLs are skipped.

-- ===========================================================================
-- Task 2: GROUP BY and HAVING together
-- ===========================================================================

-- 2a. Per-author summary: book_count and avg_published_year
-- LEFT JOIN so an author with no books still appears (Jemisin, book_count 0).
-- COUNT(b.id) - not COUNT(*) - so "no books" is 0, not 1: the LEFT JOIN pads
-- the unmatched row with NULLs and COUNT(*) would happily count that row.
-- GROUP BY a.id, a.name satisfies MySQL 8's ONLY_FULL_GROUP_BY mode (the
-- default) without relying on the "functionally dependent on the PK" relaxation.
SELECT
    a.name                    AS author_name,
    COUNT(b.id)               AS book_count,
    AVG(b.published_year)     AS avg_published_year
FROM authors AS a
LEFT JOIN books AS b ON b.author_id = a.id
GROUP BY a.id, a.name
ORDER BY a.id;

-- Expected:
-- +---------------------------+------------+--------------------+
-- | author_name               | book_count | avg_published_year |
-- +---------------------------+------------+--------------------+
-- | Chimamanda Ngozi Adichie  |          2 |          2009.5000 |
-- | Haruki Murakami           |          1 |          1987.0000 |
-- | Brandon Sanderson         |          2 |          2022.5000 |
-- | Ursula K. Le Guin         |          1 |          1969.0000 |
-- | N. K. Jemisin             |          0 |               NULL |
-- +---------------------------+------------+--------------------+

-- 2b. Only authors with MORE THAN ONE book.
-- FIRST ATTEMPT - putting the aggregate in WHERE:
--
-- SELECT a.name AS author_name, COUNT(b.id) AS book_count
-- FROM authors AS a
-- JOIN books AS b ON b.author_id = a.id
-- WHERE COUNT(b.id) > 1
-- GROUP BY a.id, a.name;
--
-- ERROR 1111 (HY000): Invalid use of group function
--
-- Why: WHERE runs BEFORE grouping. At that point there are no groups yet, so
-- COUNT(b.id) has nothing to count and MySQL rejects the query outright. The
-- error names the mechanism: a "group function" (aggregate) is invalid there.
-- Filtering on the result of an aggregate must happen AFTER grouping, which is
-- exactly what HAVING is for.

-- CORRECT - filter with HAVING:
SELECT
    a.name    AS author_name,
    COUNT(b.id) AS book_count
FROM authors AS a
JOIN books AS b ON b.author_id = a.id
GROUP BY a.id, a.name
HAVING COUNT(b.id) > 1
ORDER BY book_count DESC, author_name;

-- Expected: 2 rows (Adichie, Sanderson). Jemisin drops out naturally here
-- because the INNER JOIN excludes her: HAVING > 1 would also drop a 0-book
-- author from the LEFT JOIN version, so either join gives the same answer.
-- +--------------------------+------------+
-- | author_name              | book_count |
-- +--------------------------+------------+
-- | Brandon Sanderson        |          2 |
-- | Chimamanda Ngozi Adichie |          2 |
-- +--------------------------+------------+

-- Mental model for clause order:
--   FROM/JOIN -> WHERE (per row) -> GROUP BY -> HAVING (per group)
--   -> SELECT (compute aggregates) -> ORDER BY -> LIMIT

-- 2c. WHERE + GROUP BY + HAVING + ORDER BY in one query
-- Only books published after 2000 qualify (WHERE); group the survivors by
-- author; keep authors with 2+ qualifying books (HAVING, evaluated on the
-- filtered rows); sort by book_count descending.
SELECT
    a.name                AS author_name,
    COUNT(b.id)           AS book_count,
    AVG(b.published_year) AS avg_published_year
FROM authors AS a
JOIN books AS b ON b.author_id = a.id
WHERE b.published_year > 2000
GROUP BY a.id, a.name
HAVING COUNT(b.id) >= 2
ORDER BY book_count DESC, author_name;

-- Expected: 2 rows - both authors have exactly 2 post-2000 books.
-- +--------------------------+------------+--------------------+
-- | author_name              | book_count | avg_published_year |
-- +--------------------------+------------+--------------------+
-- | Brandon Sanderson        |          2 |          2022.5000 |
-- | Chimamanda Ngozi Adichie |          2 |          2009.5000 |
-- +--------------------------+------------+--------------------+
--
-- Watch the WHERE/HAVING split: WHERE removed the 1987 and 1969 books before
-- counting, which is why Murakami and Le Guin neither reach 2 nor appear.
-- Putting "published_year > 2000" in HAVING would be a logic error - HAVING
-- sees grouped data, not individual years, and cannot filter rows.

-- Sanity check that the counts above are over the filtered set only:
SELECT COUNT(*) AS books_after_2000 FROM books WHERE published_year > 2000;
-- Expected: 4 (2006, 2013, 2022, 2023)
