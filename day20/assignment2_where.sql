-- Assignment 2: WHERE — Filtering Precisely (MySQL 8.4)
USE library_practice;

-- 1. Six filters: comparison, BETWEEN, IN, LIKE, IS NULL, combined AND/OR
SELECT id, title, published_year FROM books WHERE published_year > 2015;
SELECT id, title, published_year FROM books WHERE published_year BETWEEN 2015 AND 2022;
SELECT id, title, author_id FROM books WHERE author_id IN (1, 2, 3);
SELECT id, title FROM books WHERE title LIKE 'D%';

-- NULL trap proof: = NULL always returns 0 rows even when NULLs exist; IS NULL finds them.
SELECT id, title, discount_price FROM books WHERE discount_price = NULL;   -- 0 rows (Empty set)
SELECT id, title, discount_price FROM books WHERE discount_price IS NULL;  -- returns rows without discount

-- Combined AND / OR with parentheses
SELECT id, title, author_id, price FROM books
WHERE author_id = 1 AND (published_year >= 2020 OR price < 50.00);

-- Stretch: BETWEEN + IN + LIKE together with explicit parentheses
SELECT id, title, published_year, author_id FROM books
WHERE (published_year BETWEEN 2015 AND 2024)
  AND author_id IN (1, 2)
  AND (title LIKE 'D%' OR title LIKE 'F%');
-- Removing parentheses around OR breaks logic because AND binds tighter than OR.

-- Reflection (SQL WHERE vs Day 18 Python filter):
-- Day 18 Python: [b for b in books if b.published_year > 2015]
-- SQL WHERE published_year > 2015 reads cleaner for data queries and filters inside MySQL before sending rows.
