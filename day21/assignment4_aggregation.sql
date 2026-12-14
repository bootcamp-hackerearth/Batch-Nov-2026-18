-- Assignment 4: Aggregation, GROUP BY, and HAVING (MySQL 8.4)
USE library_practice;

-- Task 1: Whole-table aggregates and COUNT(*) vs COUNT(col)
SELECT COUNT(*) AS total_books FROM books;
SELECT MIN(published_year) AS earliest_year, MAX(published_year) AS latest_year FROM books;

-- Add one NULL rating row if not already present so COUNT(*) vs COUNT(rating) differs
INSERT INTO reviews (book_id, rating)
SELECT 5, NULL
WHERE NOT EXISTS (SELECT 1 FROM reviews WHERE book_id = 5 AND rating IS NULL);

SELECT
    COUNT(*) AS total_reviews,
    COUNT(rating) AS non_null_ratings,
    AVG(rating) AS avg_rating
FROM reviews;
-- COUNT(*) counts all 5 review rows including the NULL rating on book 5,
-- while COUNT(rating) and AVG(rating) ignore NULLs and operate on the 4 non-NULL ratings.

-- Task 2.1: Per-author summary with JOIN + GROUP BY
SELECT
    a.name AS author_name,
    COUNT(b.id) AS book_count,
    ROUND(AVG(b.published_year), 1) AS avg_published_year
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
GROUP BY a.id, a.name;

-- Task 2.2: Deliberate WHERE-with-aggregate error, then HAVING fix
-- SELECT a.name, COUNT(b.id) FROM authors AS a
-- INNER JOIN books AS b ON b.author_id = a.id
-- WHERE COUNT(b.id) > 1 GROUP BY a.id, a.name;
-- Exact MySQL 8.4 error:
-- ERROR 1111 (HY000): Invalid use of group function

SELECT
    a.name AS author_name,
    COUNT(b.id) AS book_count
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
GROUP BY a.id, a.name
HAVING COUNT(b.id) > 1;

-- Task 2.3: Full pipeline (WHERE -> GROUP BY -> HAVING -> ORDER BY)
SELECT
    a.name AS author_name,
    COUNT(b.id) AS book_count
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
WHERE b.published_year > 2000
GROUP BY a.id, a.name
HAVING COUNT(b.id) >= 2
ORDER BY book_count DESC;

-- Stretch: HAVING on a DIFFERENT aggregate than SELECT
SELECT
    a.name AS author_name,
    COUNT(DISTINCT b.id) AS book_count
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
INNER JOIN reviews AS r ON r.book_id = b.id
GROUP BY a.id, a.name
HAVING AVG(r.rating) > 4;

-- Reflection (execution order):
-- 1. WHERE filtered out individual books published in or before 2000 before any grouping.
-- 2. GROUP BY collapsed the remaining joined rows into one group per author.
-- 3. HAVING kept only author groups with 2 or more post-2000 books.
-- 4. ORDER BY sorted those surviving author groups by book_count descending.

