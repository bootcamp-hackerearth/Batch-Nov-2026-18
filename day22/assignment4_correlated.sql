-- Assignment 4: Correlated Subqueries vs Derived-Table JOIN (MySQL 8.4)
USE library_practice;

-- 1. Correlated subquery: books priced above the average price of books by the SAME author
SELECT b1.id, b1.title, b1.author_id, b1.price
FROM books AS b1
WHERE b1.price > (
    SELECT AVG(b2.price)
    FROM books AS b2
    WHERE b2.author_id = b1.author_id
);

-- 2. Same question as a derived-table INNER JOIN (matches Task 1 rows identically)
SELECT b.id, b.title, b.author_id, b.price
FROM books AS b
INNER JOIN (
    SELECT author_id, AVG(price) AS author_avg_price
    FROM books
    GROUP BY author_id
) AS avgs ON b.author_id = avgs.author_id
WHERE b.price > avgs.author_avg_price;

-- 3. Second correlated subquery: each author's most expensive book (equals MAX for THAT author)
SELECT b1.author_id, b1.title, b1.price
FROM books AS b1
WHERE b1.price = (
    SELECT MAX(b2.price)
    FROM books AS b2
    WHERE b2.author_id = b1.author_id
);
-- References b1.author_id from the outer query inside the inner WHERE clause, so the threshold
-- changes per author instead of comparing every book against one global maximum price.

-- Stretch: inspect execution plans with EXPLAIN for both Task 1 versions
EXPLAIN
SELECT b1.id, b1.title, b1.author_id, b1.price
FROM books AS b1
WHERE b1.price > (
    SELECT AVG(b2.price) FROM books AS b2 WHERE b2.author_id = b1.author_id
);

EXPLAIN
SELECT b.id, b.title, b.author_id, b.price
FROM books AS b
INNER JOIN (
    SELECT author_id, AVG(price) AS author_avg_price FROM books GROUP BY author_id
) AS avgs ON b.author_id = avgs.author_id
WHERE b.price > avgs.author_avg_price;
-- On this small practice table (~9 rows), both run in < 1 ms; at large scale the derived-table
-- JOIN computes each author average once instead of scanning per outer book row.

-- Reflection:
-- The inner SELECT references b1.author_id from the row currently being inspected in the outer
-- query, so the filter group (and resulting average price) changes for every outer row's author
-- and cannot be evaluated once beforehand as a single fixed value.
