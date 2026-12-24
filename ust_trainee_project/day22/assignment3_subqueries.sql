
-- =====================================================
-- DAY 22 - ASSIGNMENT 3
-- Topic: Scalar, Table and FROM-Clause Subqueries
-- Database: day22_library
-- =====================================================

USE day22_library;


-- =====================================================
-- TASK 1: SCALAR SUBQUERY
-- Find books priced above the average price of all books
-- =====================================================

SELECT
    title,
    price
FROM books
WHERE price > (
    SELECT AVG(price)
    FROM books
)
ORDER BY price DESC;


/*
EXPLANATION:

Inner query:
SELECT AVG(price) FROM books;

Calculates ONE value: the average price of all books.

Outer query:
SELECT title, price FROM books
WHERE price > (...);

Displays books whose price is greater than that average.

This is called a SCALAR subquery because the inner query
returns a single value.
*/


-- =====================================================
-- TASK 2: TABLE SUBQUERY USING IN
-- Find books written by authors from the United Kingdom
-- =====================================================

SELECT
    title,
    author_id,
    price
FROM books
WHERE author_id IN (
    SELECT author_id
    FROM authors
    WHERE country = 'United Kingdom'
)
ORDER BY title;


/*
EXPLANATION:

Inner query:
SELECT author_id
FROM authors
WHERE country = 'United Kingdom';

Returns a list of author IDs belonging to UK authors.

Outer query:
WHERE author_id IN (...);

Finds books whose author_id matches any ID in that list.

This is a TABLE subquery because the inner query can
return multiple rows.
*/


-- =====================================================
-- TASK 3: SUBQUERY IN SELECT LIST
-- Display every book with the overall average price
-- =====================================================

SELECT
    title,
    price,
    (SELECT AVG(price) FROM books) AS overall_average_price
FROM books
ORDER BY title;


/*
EXPLANATION:

The inner query calculates the average price of all books.

The outer query displays:
1. Book title
2. Individual book price
3. Overall average price

The overall_average_price column contains the same
average value for every book.
*/


-- =====================================================
-- TASK 4: DERIVED TABLE (SUBQUERY IN FROM)
-- Calculate average price per author.
-- Display authors whose average price is above Rs. 400.
-- =====================================================

SELECT
    a.author_name,
    aa.author_id,
    aa.average_price
FROM (
    SELECT
        author_id,
        AVG(price) AS average_price
    FROM books
    GROUP BY author_id
) AS aa
INNER JOIN authors AS a
    ON aa.author_id = a.author_id
WHERE aa.average_price > 400
ORDER BY aa.average_price DESC;


/*
EXPLANATION:

Inner query:
SELECT author_id, AVG(price)
FROM books
GROUP BY author_id;

Calculates the average book price for each author.

The result is temporarily treated as a table called aa.

Outer query:
1. Joins the derived table with authors.
2. Displays author names and average prices.
3. Filters authors whose average price is above Rs. 400.

IMPORTANT:
A derived table MUST have an alias.
Here, the alias is aa.
*/


-- =====================================================
-- STRETCH TASK:
-- REWRITE TASK 2 USING INNER JOIN
-- =====================================================

SELECT
    DISTINCT b.title,
    b.author_id,
    b.price
FROM books AS b
INNER JOIN authors AS a
    ON b.author_id = a.author_id
WHERE a.country = 'United Kingdom'
ORDER BY b.title;


/*
COMPARISON:

Task 2 uses a subquery with IN.
The stretch task uses INNER JOIN.

Both queries identify books written by authors
from the United Kingdom.

Since each book has one author, both should return
the same books without duplicate rows.

The result order is controlled by ORDER BY.
*/


-- =====================================================
-- REFLECTION:
-- DERIVED TABLE ALIAS REQUIREMENT
-- =====================================================

/*
1. Why does MySQL require an alias for a derived table?

A derived table is a temporary result set used by
the outer query. MySQL requires it to have a name
so the outer query can reference its columns.

2. Example of an invalid derived table:

SELECT *
FROM (
    SELECT author_id, AVG(price) AS average_price
    FROM books
    GROUP BY author_id
);

This produces an error because the derived table
does not have an alias.

Expected MySQL error:

ERROR 1248 (42000):
Every derived table must have its own alias.

3. Correct version:

SELECT *
FROM (
    SELECT author_id, AVG(price) AS average_price
    FROM books
    GROUP BY author_id
) AS author_averages;

The alias author_averages gives the derived table
a name that the outer query can use.
*/
