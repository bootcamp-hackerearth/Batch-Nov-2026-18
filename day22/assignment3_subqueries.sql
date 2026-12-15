-- Assignment 3: Scalar, Table, SELECT-List, and Derived-Table Subqueries (MySQL 8.4)
USE library_practice;

-- 1. Scalar subquery: books priced above the overall average price
SELECT title, price
FROM books
WHERE price > (SELECT AVG(price) FROM books)
ORDER BY price DESC;

-- 2. Table subquery with IN: books written by UK authors
SELECT title, published_year, price
FROM books
WHERE author_id IN (
    SELECT id FROM authors WHERE country = 'UK'
);

-- 3. SELECT-list subquery: each book alongside overall average price
SELECT
    title,
    price,
    (SELECT ROUND(AVG(price), 2) FROM books) AS overall_avg_price
FROM books;

-- 4. Derived table (FROM subquery, aliased): average price per author above 45.00
SELECT author_avgs.author_id, author_avgs.avg_price
FROM (
    SELECT author_id, ROUND(AVG(price), 2) AS avg_price
    FROM books
    GROUP BY author_id
) AS author_avgs
WHERE author_avgs.avg_price > 45.00;

-- Stretch: rewrite Task 2 (IN) as an equivalent INNER JOIN
SELECT b.title, b.published_year, b.price
FROM books AS b
INNER JOIN authors AS a ON b.author_id = a.id
WHERE a.country = 'UK';
-- Both queries return the same rows (because authors.id is a unique PK, no duplicate rows occur;
-- without an ORDER BY clause, row order may differ depending on the optimizer's scan vs join order).

-- Reflection:
-- Without an alias (removing AS author_avgs), MySQL refuses with:
-- ERROR 1248 (42000): Every derived table must have its own alias
-- The alias is mandatory because the outer SELECT/WHERE/JOIN needs a table name to reference
-- the temporary result set's columns unambiguously in the SQL grammar.
