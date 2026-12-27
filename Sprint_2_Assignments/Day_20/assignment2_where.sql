
USE library_practice;

-- Reuse the books table from Assignment 1 (5 rows). Add a NULLable column so
-- the IS NULL filter (Task 1e) has real NULL values to test against.
ALTER TABLE books ADD COLUMN read_at DATE;

-- Seed some read_at values, leaving two books NULL on purpose:
UPDATE books SET read_at = '2026-01-15' WHERE id = 1;   -- Half of a Yellow Sun
UPDATE books SET read_at = '2026-02-01' WHERE id = 3;   -- Norwegian Wood
UPDATE books SET read_at = '2026-03-10' WHERE id = 5;   -- The Lost Metal
-- ids 2 (Americanah) and 4 (Tress of the Emerald Sea) stay NULL.

-- ===========================================================================
-- Task 1: six distinct filters, six distinct clauses
-- ===========================================================================

-- 1a. Comparison: published after 2015
SELECT id, title, published_year, author_id, read_at
FROM books
WHERE published_year > 2015;

-- Expected:
-- +----+--------------------------+----------------+-----------+------------+
-- | id | title                    | published_year | author_id | read_at    |
-- +----+--------------------------+----------------+-----------+------------+
-- | 4  | Tress of the Emerald Sea | 2023           | 3         | NULL       |
-- | 5  | The Lost Metal           | 2022           | 3         | 2026-03-10 |
-- +----+--------------------------+----------------+-----------+------------+

-- 1b. BETWEEN: year range, inclusive both ends
SELECT id, title, published_year, author_id, read_at
FROM books
WHERE published_year BETWEEN 2000 AND 2010;

-- Expected:
-- +----+----------------------+----------------+-----------+------------+
-- | id | title                | published_year | author_id | read_at    |
-- +----+----------------------+----------------+-----------+------------+
-- | 1  | Half of a Yellow Sun | 2006           | 1         | 2026-01-15 |
-- +----+----------------------+----------------+-----------+------------+

-- 1c. IN: three specific author_ids
SELECT id, title, published_year, author_id, read_at
FROM books
WHERE author_id IN (1, 2);

-- Equivalent to: author_id = 1 OR author_id = 2
-- Expected:
-- +----+----------------------+----------------+-----------+------------+
-- | id | title                | published_year | author_id | read_at    |
-- +----+----------------------+----------------+-----------+------------+
-- | 1  | Half of a Yellow Sun | 2006           | 1         | 2026-01-15 |
-- | 2  | Americanah           | 2013           | 1         | NULL       |
-- | 3  | Norwegian Wood       | 1987           | 2         | 2026-02-01 |
-- +----+----------------------+----------------+-----------+------------+

-- 1d. LIKE: titles starting with 'A'
SELECT id, title, published_year, author_id, read_at
FROM books
WHERE title LIKE 'A%';

-- Expected:
-- +----+------------+----------------+-----------+---------+
-- | id | title      | published_year | author_id | read_at |
-- +----+------------+----------------+-----------+---------+
-- | 2  | Americanah | 2013           | 1         | NULL    |
-- +----+------------+----------------+-----------+---------+

-- 1e. NULL - FIRST the wrong version, then the fix.

-- WRONG: = NULL never matches anything, even with NULLs present.
SELECT id, title, published_year, author_id, read_at
FROM books
WHERE read_at = NULL;

-- Expected: 0 rows returned
-- +----+-------+----------------+-----------+---------+
-- | id | title | published_year | author_id | read_at |
-- +----+-------+----------------+-----------+---------+
-- +----+-------+----------------+-----------+---------+

-- CORRECT: IS NULL returns the rows that actually have NULL.
SELECT id, title, published_year, author_id, read_at
FROM books
WHERE read_at IS NULL;

-- Expected:
-- +----+--------------------------+----------------+-----------+---------+
-- | id | title                    | published_year | author_id | read_at |
-- +----+--------------------------+----------------+-----------+---------+
-- | 2  | Americanah               | 2013           | 1         | NULL    |
-- | 4  | Tress of the Emerald Sea | 2023           | 3         | NULL    |
-- +----+--------------------------+----------------+-----------+---------+

-- 1f. Combined AND/OR with parentheses
SELECT id, title, published_year, author_id, read_at
FROM books
WHERE author_id = 1 AND (published_year >= 2010 OR title LIKE 'A%');

-- Expected:
-- +----+------------+----------------+-----------+---------+
-- | id | title      | published_year | author_id | read_at |
-- +----+------------+----------------+-----------+---------+
-- | 2  | Americanah | 2013           | 1         | NULL    |
-- +----+------------+----------------+-----------+---------+
