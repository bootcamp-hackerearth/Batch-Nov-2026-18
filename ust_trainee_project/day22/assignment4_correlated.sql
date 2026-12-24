
-- =====================================================
-- DAY 22 - ASSIGNMENT 4
-- Topic: Correlated Subqueries
-- Database: day22_library
-- =====================================================

USE day22_library;


-- =====================================================
-- TASK 1: CORRELATED SUBQUERY
-- Find books priced above the average price
-- of books written by the SAME author.
-- =====================================================

SELECT
    b.book_id,
    b.title,
    b.author_id,
    b.price
FROM books AS b
WHERE b.price > (
    SELECT AVG(inner_b.price)
    FROM books AS inner_b
    WHERE inner_b.author_id = b.author_id
)
ORDER BY b.author_id, b.price DESC;


/*
EXPLANATION:

Outer query:
SELECT books from books AS b.

Inner query:
SELECT AVG(inner_b.price)
FROM books AS inner_b
WHERE inner_b.author_id = b.author_id;

The important condition is:

inner_b.author_id = b.author_id

inner_b.author_id belongs to the inner query.
b.author_id belongs to the outer query.

The inner query uses the author_id of the current
outer book to calculate that author's average price.

Example:

If the outer row is a George Orwell book,
the inner query calculates George Orwell's average.

If the outer row is a J. K. Rowling book,
the inner query calculates J. K. Rowling's average.

Therefore, each book is compared against its
own author's average, not the overall average.
*/


-- =====================================================
-- TASK 2: REWRITE TASK 1 USING A DERIVED TABLE + JOIN
-- =====================================================

SELECT
    b.book_id,
    b.title,
    b.author_id,
    b.price,
    aa.average_price
FROM books AS b
INNER JOIN (
    SELECT
        author_id,
        AVG(price) AS average_price
    FROM books
    GROUP BY author_id
) AS aa
    ON b.author_id = aa.author_id
WHERE b.price > aa.average_price
ORDER BY b.author_id, b.price DESC;


/*
EXPLANATION:

The derived table calculates the average price
for every author:

SELECT author_id, AVG(price)
FROM books
GROUP BY author_id;

It produces a temporary result containing:

author_id | average_price

The outer query joins this result with books
using author_id.

Finally, it checks:

b.price > aa.average_price

This produces the same qualifying books as Task 1.

DIFFERENCE:

Task 1:
Uses a correlated subquery that depends on the
current outer book row.

Task 2:
Calculates the average price for each author
in a grouped derived table and joins the result.
*/


-- =====================================================
-- TASK 3: SECOND CORRELATED SUBQUERY
-- Find authors who have more books than the
-- average number of books per author.
-- =====================================================

SELECT
    a.author_id,
    a.author_name,
    (
        SELECT COUNT(*)
        FROM books AS b
        WHERE b.author_id = a.author_id
    ) AS total_books
FROM authors AS a
WHERE (
    SELECT COUNT(*)
    FROM books AS b
    WHERE b.author_id = a.author_id
) > (
    SELECT AVG(author_book_counts.book_count)
    FROM (
        SELECT
            a2.author_id,
            COUNT(b2.book_id) AS book_count
        FROM authors AS a2
        LEFT JOIN books AS b2
            ON a2.author_id = b2.author_id
        GROUP BY a2.author_id
    ) AS author_book_counts
)
ORDER BY total_books DESC;


/*
EXPLANATION:

The outer query checks each author.

The correlated subquery:

SELECT COUNT(*)
FROM books AS b
WHERE b.author_id = a.author_id

Counts the books written by the current author.

The condition compares that count against the
average number of books per author.

The average is calculated using a derived table.

LEFT JOIN ensures that authors with zero books
are included when calculating the average.

WHY IS THIS CORRELATED?

The inner COUNT query refers to:

a.author_id

This author_id comes from the outer authors query.

Therefore, the count changes for each author being
checked. It cannot produce one fixed count for
all authors independently.
*/


-- =====================================================
-- STRETCH TASK: COMPARE EXECUTION PLANS
-- =====================================================

-- Execution plan for the correlated subquery:

EXPLAIN ANALYZE
SELECT
    b.book_id,
    b.title,
    b.author_id,
    b.price
FROM books AS b
WHERE b.price > (
    SELECT AVG(inner_b.price)
    FROM books AS inner_b
    WHERE inner_b.author_id = b.author_id
);


-- Execution plan for the derived-table JOIN:

EXPLAIN ANALYZE
SELECT
    b.book_id,
    b.title,
    b.author_id,
    b.price
FROM books AS b
INNER JOIN (
    SELECT
        author_id,
        AVG(price) AS average_price
    FROM books
    GROUP BY author_id
) AS aa
    ON b.author_id = aa.author_id
WHERE b.price > aa.average_price;


/*
STRETCH OBSERVATION:

EXPLAIN ANALYZE executes the query and reports
actual execution details and timing.

Compare the actual execution time of both queries.

Do not assume one is faster without checking the
output on your own database.

A small practice dataset may show little or no
meaningful performance difference.

At larger scale, a grouped derived-table JOIN can
often avoid repeatedly calculating group averages.
*/


-- =====================================================
-- REFLECTION
-- =====================================================

/*
1. What makes the Task 1 inner query depend on
   the outer query?

The inner query uses b.author_id from the current
outer book row. When the outer row changes to a
different book, its author_id may also change.
Therefore, the average being calculated changes
according to the current book's author.

2. Why can't the Task 1 inner query run once and
   produce one fixed answer?

Because the author_id supplied to the inner query
is different for books belonging to different authors.
It must calculate the average using the current
outer row's author_id.

3. Which query is easier to understand?

The correlated version expresses the comparison
directly and can be easier to read.

The JOIN version calculates the group averages
first and then compares each book against them.

4. Which query is faster?

This must be determined using EXPLAIN ANALYZE
on the actual dataset. The JOIN approach can be
more efficient on larger datasets, but performance
depends on the query plan, indexes and data size.
*/
