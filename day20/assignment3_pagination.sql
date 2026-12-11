-- Assignment 3: ORDER BY, LIMIT, and OFFSET (MySQL 8.4)
USE library_practice;

-- 1. Sort by published_year DESC, then title ASC as tiebreaker
SELECT id, title, published_year FROM books
ORDER BY published_year DESC, title ASC;

-- 2. Pagination (per_page = 2): OFFSET = (page - 1) * per_page
-- Page 1: (1 - 1) * 2 = 0
SELECT id, title, published_year FROM books ORDER BY id ASC LIMIT 2 OFFSET 0;
-- Page 2: (2 - 1) * 2 = 2
SELECT id, title, published_year FROM books ORDER BY id ASC LIMIT 2 OFFSET 2;
-- Page 3: (3 - 1) * 2 = 4
SELECT id, title, published_year FROM books ORDER BY id ASC LIMIT 2 OFFSET 4;

-- 3. Combine filter + sort + pagination (page 1, 3 per page)
SELECT id, title, published_year FROM books
WHERE published_year > 2015
ORDER BY published_year DESC, id ASC
LIMIT 3 OFFSET 0;

-- Stretch: Adding id ASC as a secondary tiebreaker guarantees stable page order when years match;
-- without a unique tiebreaker, MySQL can return tied rows in shifting order across pages.

-- Reflection (OFFSET formula):
-- OFFSET means: skip (page - 1) * per_page rows before returning up to per_page rows.
-- For page = 3 and per_page = 4: (3 - 1) * 4 = 8 (matches Python start = 8).
