
USE library_practice;

-- Recreate the Day 19/20 schema + reviews so this script is self-contained.
-- Same data as assignment1_innerjoin.sql, so the row counts line up.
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

-- Book 2 (Americanah) has NO reviews on purpose.
INSERT INTO reviews (book_id, rating) VALUES
    (1, 5),
    (1, 4),
    (3, 5),
    (3, 3),
    (4, 4),
    (5, 2);

-- ===========================================================================
-- Task 1: the authors -> books -> reviews join as a LEFT JOIN
-- ===========================================================================
-- Assignment 1 used INNER JOIN for every step. Only the reviews step can drop
-- a book (authors and books are guaranteed to match via the NOT NULL FK), so
-- that step becomes LEFT JOIN: keep every book, and fill in NULL for the
-- review columns when there is no review.
--
-- LEFT JOIN keeps every row of the LEFT table (books). Putting books on the
-- left is what guarantees "every book appears".

SELECT
    a.name   AS author_name,
    b.title  AS book_title,
    r.rating AS review_rating
FROM authors AS a
INNER JOIN books AS b   ON b.author_id = a.id
LEFT  JOIN reviews AS r ON r.book_id   = b.id
ORDER BY a.name, b.title, r.id;

-- Expected: 7 rows (Assignment 1's INNER JOIN version returned 6)
-- +--------------------------+--------------------------+---------------+
-- | author_name              | book_title               | review_rating |
-- +--------------------------+--------------------------+---------------+
-- | Chimamanda Ngozi Adichie | Americanah               | NULL          |
-- | Chimamanda Ngozi Adichie | Half of a Yellow Sun     | 5             |
-- | Chimamanda Ngozi Adichie | Half of a Yellow Sun     | 4             |
-- | Haruki Murakami          | Norwegian Wood           | 5             |
-- | Haruki Murakami          | Norwegian Wood           | 3             |
-- | Brandon Sanderson        | The Lost Metal           | 2             |
-- | Brandon Sanderson        | Tress of the Emerald Sea | 4             |
-- +--------------------------+--------------------------+---------------+

-- Why 7 instead of 6:
--   The INNER JOIN needed a matching review to emit a row, so "Americanah"
--   (no reviews) vanished and only the 6 review rows survived. The LEFT JOIN
--   keeps that book anyway and pads its review columns with NULL, so we get
--   the same 6 review rows + 1 unreviewed-book row = 7.
--   Rule: LEFT JOIN row count = matching rows + one row per unmatched LEFT row.
--   (It is never less than the LEFT table's row count.)

-- The counts mean different things once NULL padding is possible:
SELECT COUNT(*)                 AS rows_returned,       -- 7: padded rows included
       COUNT(r.id)              AS review_rows,         -- 6: NULLs are not counted
       COUNT(DISTINCT b.id)     AS distinct_books,      -- 5: every book appears
       COUNT(*) - COUNT(r.id)   AS books_without_review -- 1
FROM authors AS a
INNER JOIN books AS b   ON b.author_id = a.id
LEFT  JOIN reviews AS r ON r.book_id   = b.id;

-- ===========================================================================
-- Task 2: only the books with zero reviews (LEFT JOIN + IS NULL)
-- ===========================================================================
-- A LEFT JOIN produces NULL in the right table's columns exactly when no
-- match existed. So testing a NOT NULL column of the right table for NULL is
-- the standard anti-join pattern: "left rows with no match".
-- Use r.id (the PK) rather than r.rating: a real review always has an id, and
-- using the PK keeps the test immune to NULLs in other columns.

SELECT
    b.id,
    b.title
FROM books AS b
LEFT JOIN reviews AS r ON r.book_id = b.id
WHERE r.id IS NULL
ORDER BY b.id;

-- Expected: 1 row - exactly the unreviewed book, nothing else
-- +----+------------+
-- | id | title      |
-- +----+------------+
-- | 2  | Americanah |
-- +----+------------+

-- ===========================================================================
-- Task 3: same query as RIGHT JOIN, then as LEFT JOIN with tables swapped
-- ===========================================================================

-- (A) RIGHT JOIN: keeps every row of the RIGHT table (books).
--     Written starting from reviews, so books is on the right.
SELECT
    b.id,
    b.title
FROM reviews AS r
RIGHT JOIN books AS b ON r.book_id = b.id
WHERE r.id IS NULL
ORDER BY b.id;

-- Expected: 1 row (id 2, Americanah)

-- (B) Equivalent LEFT JOIN with the table order swapped: same two tables,
--     mirrored, with the same ON condition. LEFT/RIGHT is just a matter of
--     which side is written first, so these two are the same query.
SELECT
    b.id,
    b.title
FROM books AS b
LEFT JOIN reviews AS r ON r.book_id = b.id
WHERE r.id IS NULL
ORDER BY b.id;

-- Expected: 1 row (id 2, Americanah)

-- Pasted results - both queries produced identical output:
-- +----+------------+
-- | id | title      |
-- +----+------------+
-- | 2  | Americanah |
-- +----+------------+

-- Confirmation that the result sets are identical in both directions:
-- rows in A missing from B, and rows in B missing from A. Both must be 0.
SELECT
    (SELECT COUNT(*) FROM (
        SELECT b.id
        FROM reviews AS r RIGHT JOIN books AS b ON r.book_id = b.id
        WHERE r.id IS NULL
    ) AS a
    WHERE NOT EXISTS (
        SELECT 1
        FROM books AS b2 LEFT JOIN reviews AS r2 ON r2.book_id = b2.id
        WHERE r2.id IS NULL AND b2.id = a.id
    )) AS in_A_not_B,
    (SELECT COUNT(*) FROM (
        SELECT b.id
        FROM books AS b LEFT JOIN reviews AS r ON r.book_id = b.id
        WHERE r.id IS NULL
    ) AS bb
    WHERE NOT EXISTS (
        SELECT 1
        FROM reviews AS r3 RIGHT JOIN books AS b3 ON r3.book_id = b3.id
        WHERE r3.id IS NULL AND b3.id = bb.id
    )) AS in_B_not_A;

-- Expected: in_A_not_B = 0, in_B_not_A = 0  -> identical result sets.

-- Note: RIGHT JOIN is legal in MySQL, but most teams standardise on LEFT JOIN
-- with the table order chosen so the preserved table is on the left - it reads
-- in the same direction you scan the query, and mixed LEFT/RIGHT joins are a
-- common source of mistakes.
