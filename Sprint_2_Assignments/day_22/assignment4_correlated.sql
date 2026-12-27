
USE library_practice;

-- Recreate the schema so this script is self-contained.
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
    price DECIMAL(6,2) NOT NULL,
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
    ('Brandon Sanderson', 'USA'),
    ('Ursula K. Le Guin', 'USA'),
    ('N. K. Jemisin', 'USA');

-- 11 books. Sanderson has 3 so at least one author beats the simple
-- "two books, pick the pricier one" pattern.
-- Per-author averages:
--   Adichie   (12.99 + 14.50) / 2          = 13.745
--   Murakami  (10.00 + 13.25) / 2          = 11.625
--   Sanderson (18.00 + 16.50 + 13.50) / 3  = 16.000
--   Le Guin   ( 9.99 + 11.50) / 2          = 10.745
--   Jemisin   (15.00 + 14.00) / 2          = 14.500
INSERT INTO books (title, published_year, isbn, price, author_id) VALUES
    ('Half of a Yellow Sun',      2006, '9780007200283', 12.99, 1),
    ('Americanah',                2013, '9780307271082', 14.50, 1),
    ('Norwegian Wood',            1987, '9780375704024', 10.00, 2),
    ('Kafka on the Shore',        2002, '9781400079278', 13.25, 2),
    ('Tress of the Emerald Sea',  2023, '9781250899668', 18.00, 3),
    ('The Lost Metal',            2022, '9780765377085', 16.50, 3),
    ('Elantris',                  2005, '9780765350374', 13.50, 3),
    ('The Left Hand of Darkness', 1969, '9780441478125',  9.99, 4),
    ('The Dispossessed',          1974, '9780061054884', 11.50, 4),
    ('The Fifth Season',          2015, '9780316229296', 15.00, 5),
    ('The Obelisk Gate',          2016, '9780316229302', 14.00, 5);

INSERT INTO reviews (book_id, rating) VALUES
    (1, 5), (2, 4), (3, 5), (4, 4), (8, 5);

-- ===========================================================================
-- Task 1: correlated subquery - books priced above THEIR OWN author's average
-- ===========================================================================
-- The inner query references b.author_id from the outer query. That is the
-- correlation: the inner AVG is not one number for the whole table, it is
-- recomputed for each outer row using only that row's author's books.
-- (Contrast with assignment 3 Task 1, where the inner AVG was independent of
-- the outer row and could be computed once.)

SELECT
    a.name  AS author_name,
    b.title AS book_title,
    b.price
FROM books AS b
JOIN authors AS a ON a.id = b.author_id
WHERE b.price > (
    SELECT AVG(b2.price)
    FROM books AS b2
    WHERE b2.author_id = b.author_id   -- outer reference: the correlation
)
ORDER BY a.name, b.price DESC;

-- Expected: 6 rows
-- +--------------------------+--------------------------+-------+
-- | author_name              | book_title               | price |
-- +--------------------------+--------------------------+-------+
-- | Brandon Sanderson        | Tress of the Emerald Sea | 18.00 |
-- | Brandon Sanderson        | The Lost Metal           | 16.50 |
-- | Chimamanda Ngozi Adichie | Americanah               | 14.50 |
-- | Haruki Murakami          | Kafka on the Shore       | 13.25 |
-- | N. K. Jemisin            | The Fifth Season         | 15.00 |
-- | Ursula K. Le Guin        | The Dispossessed         | 11.50 |
-- +--------------------------+--------------------------+-------+
--
-- Per author:
--   Sanderson: 18.00 and 16.50 beat his 16.000 average; 13.50 does not.
--   Adichie:   14.50 beats 13.745.         Murakami: 13.25 beats 11.625.
--   Jemisin:   15.00 beats 14.500.         Le Guin:  11.50 beats 10.745.
-- Note how Sanderson is the reason this is not "top book per author":
-- a correlated comparison naturally allows 0, 1, or many winners per group.

-- The subquery cannot stand alone - it depends on the outer row for b.author_id:
--   SELECT AVG(b2.price) FROM books AS b2 WHERE b2.author_id = b.author_id;
--   ERROR 1054 (42S22): Unknown column 'b.author_id' in 'where clause'

-- ===========================================================================
-- Task 2: the same question as a derived-table JOIN
-- ===========================================================================
-- Compute the per-author average ONCE in a derived table (grouped by
-- author_id), then join it back to books and compare plain columns:
-- b.price > pa.avg_price. No inner query depends on the outer row any more.

SELECT
    a.name  AS author_name,
    b.title AS book_title,
    b.price
FROM books AS b
JOIN (
    SELECT author_id, AVG(price) AS avg_price
    FROM books
    GROUP BY author_id
) AS pa          ON pa.author_id = b.author_id
JOIN authors AS a ON a.id = b.author_id
WHERE b.price > pa.avg_price
ORDER BY a.name, b.price DESC;

-- Expected: IDENTICAL 6 rows in the same order as Task 1
-- +--------------------------+--------------------------+-------+
-- | author_name              | book_title               | price |
-- +--------------------------+--------------------------+-------+
-- | Brandon Sanderson        | Tress of the Emerald Sea | 18.00 |
-- | Brandon Sanderson        | The Lost Metal           | 16.50 |
-- | Chimamanda Ngozi Adichie | Americanah               | 14.50 |
-- | Haruki Murakami          | Kafka on the Shore       | 13.25 |
-- | N. K. Jemisin            | The Fifth Season         | 15.00 |
-- | Ursula K. Le Guin        | The Dispossessed         | 11.50 |
-- +--------------------------+--------------------------+-------+

-- Confirm both queries return the same row count:
SELECT
    (SELECT COUNT(*) FROM books AS b
     WHERE b.price > (SELECT AVG(b2.price) FROM books AS b2
                      WHERE b2.author_id = b.author_id)) AS correlated_rows,
    (SELECT COUNT(*) FROM books AS b
     JOIN (SELECT author_id, AVG(price) AS avg_price FROM books
           GROUP BY author_id) AS pa ON pa.author_id = b.author_id
     WHERE b.price > pa.avg_price) AS joined_rows;
-- Expected: correlated_rows = 6, joined_rows = 6

-- Confirm the row SETS are identical, not just their sizes: report any book
-- that appears in one result but not the other. Both halves must be empty.
SELECT 'only_in_correlated' AS side, b.title, b.price
FROM books AS b
WHERE b.price > (SELECT AVG(b2.price) FROM books AS b2
                 WHERE b2.author_id = b.author_id)
  AND NOT EXISTS (
      SELECT 1
      FROM books AS b3
      JOIN (SELECT author_id, AVG(price) AS avg_price FROM books
            GROUP BY author_id) AS pa ON pa.author_id = b3.author_id
      WHERE b3.id = b.id AND b3.price > pa.avg_price
  )
UNION ALL
SELECT 'only_in_join', b.title, b.price
FROM books AS b
JOIN (SELECT author_id, AVG(price) AS avg_price FROM books
      GROUP BY author_id) AS pa ON pa.author_id = b.author_id
WHERE b.price > pa.avg_price
  AND NOT EXISTS (
      SELECT 1 FROM books AS b2
      WHERE b2.id = b.id
        AND b2.price > (SELECT AVG(b3.price) FROM books AS b3
                        WHERE b3.author_id = b2.author_id)
  );

-- Expected: Empty set (0 rows) - neither side has a row the other lacks.

-- Why the shapes differ but the answers match:
--   Correlated subquery: conceptually runs the inner SELECT once per outer
--     row (11 evaluations here), each time with a different author_id.
--   Derived-table JOIN: runs one grouped SELECT to build the 5-row summary,
--     then joins it - one pass instead of one-per-row. Optimizers often
--     rewrite the correlated form into a join automatically, but writing the
--     join explicitly makes the single computation obvious and portable.

-- ===========================================================================
-- Task 3: my own correlated subquery - price rank WITHIN each author's books
-- ===========================================================================
-- Question: for every book, how many OTHER books by the same author cost
-- more than it? The most expensive book for each author gets 0, the second
-- gets 1, and so on - a per-author ranking without window functions.
--
-- What makes it correlated: the inner query's WHERE references TWO columns
-- from the outer row - b.author_id (same author) and b.price (costs more).
-- Neither value is known when the subquery is written; both change for every
-- outer row, so MySQL cannot evaluate the inner query once and reuse it. It
-- must run per row, producing a different count each time.

SELECT
    a.name AS author_name,
    b.title AS book_title,
    b.price,
    (
        SELECT COUNT(*)
        FROM books AS b2
        WHERE b2.author_id = b.author_id   -- correlation 1: same author
          AND b2.price > b.price           -- correlation 2: pricier than this book
    ) AS pricier_same_author
FROM books AS b
JOIN authors AS a ON a.id = b.author_id
ORDER BY a.name, b.price DESC;

-- Expected: 11 rows
-- +--------------------------+---------------------------+-------+---------------------+
-- | author_name              | book_title                | price | pricier_same_author |
-- +--------------------------+---------------------------+-------+---------------------+
-- | Brandon Sanderson        | Tress of the Emerald Sea  | 18.00 |                   0 |
-- | Brandon Sanderson        | The Lost Metal            | 16.50 |                   1 |
-- | Brandon Sanderson        | Elantris                  | 13.50 |                   2 |
-- | Chimamanda Ngozi Adichie | Americanah                | 14.50 |                   0 |
-- | Chimamanda Ngozi Adichie | Half of a Yellow Sun      | 12.99 |                   1 |
-- | Haruki Murakami          | Kafka on the Shore        | 13.25 |                   0 |
-- | Haruki Murakami          | Norwegian Wood            | 10.00 |                   1 |
-- | N. K. Jemisin            | The Fifth Season          | 15.00 |                   0 |
-- | N. K. Jemisin            | The Obelisk Gate          | 14.00 |                   1 |
-- | Ursula K. Le Guin        | The Dispossessed          | 11.50 |                   0 |
-- | Ursula K. Le Guin        | The Left Hand of Darkness |  9.99 |                   1 |
-- +--------------------------+---------------------------+-------+---------------------+

-- Compare with a plain (uncorrelated) scalar subquery from assignment 3,
-- (SELECT AVG(price) FROM books): that returns one constant no matter which
-- outer row is being processed, so it can be evaluated once. This one cannot:
-- run it alone and MySQL reports
--   ERROR 1054 (42S22): Unknown column 'b.author_id' in 'where clause'
-- because b.author_id and b.price only exist in the outer query's row.
--
-- Which rows pass the correlation test:
--   * Removing "b2.author_id = b.author_id" makes it a global count of all
--     pricier books in the catalog - no longer per-group.
--   * Removing "b2.price > b.price" makes it a per-author book count that is
--     the same on every row for that author - no longer per-row.
--   Together they make the value depend on the current outer row.
--
-- Modern alternative: window functions (RANK() OVER (PARTITION BY author_id
-- ORDER BY price DESC)) do this in one pass, but the correlated COUNT is the
-- classic pre-window way and shows exactly what "correlated" buys you.
