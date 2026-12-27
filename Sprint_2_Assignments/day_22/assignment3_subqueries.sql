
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

-- 10 books, 2 per author. Overall average price = 135.73 / 10 = 13.573.
INSERT INTO books (title, published_year, isbn, price, author_id) VALUES
    ('Half of a Yellow Sun',      2006, '9780007200283', 12.99, 1),
    ('Americanah',                2013, '9780307271082', 14.50, 1),
    ('Norwegian Wood',            1987, '9780375704024', 10.00, 2),
    ('Kafka on the Shore',        2002, '9781400079278', 13.25, 2),
    ('Tress of the Emerald Sea',  2023, '9781250899668', 18.00, 3),
    ('The Lost Metal',            2022, '9780765377085', 16.50, 3),
    ('The Left Hand of Darkness', 1969, '9780441478125',  9.99, 4),
    ('The Dispossessed',          1974, '9780061054884', 11.50, 4),
    ('The Fifth Season',          2015, '9780316229296', 15.00, 5),
    ('The Obelisk Gate',          2016, '9780316229302', 14.00, 5);

INSERT INTO reviews (book_id, rating) VALUES
    (1, 5), (2, 4), (3, 5), (4, 4), (7, 5);

-- ===========================================================================
-- Task 1: scalar subquery - books priced above the overall average
-- ===========================================================================
-- The subquery returns exactly ONE row, ONE column (a single value), which
-- the outer WHERE compares against each row's price. It is uncorrelated, so
-- MySQL can evaluate it once and reuse the result for every row.

SELECT title, price
FROM books
WHERE price > (SELECT AVG(price) FROM books)
ORDER BY price DESC;

-- Expected: 5 rows (overall average = 13.573, so price must be >= 14.00)
-- +----------------------------+-------+
-- | title                      | price |
-- +----------------------------+-------+
-- | Tress of the Emerald Sea   | 18.00 |
-- | The Lost Metal             | 16.50 |
-- | The Fifth Season           | 15.00 |
-- | Americanah                 | 14.50 |
-- | The Obelisk Gate           | 14.00 |
-- +----------------------------+-------+

-- Show the threshold alongside the rows so the comparison is visible:
SELECT title, price, ROUND((SELECT AVG(price) FROM books), 2) AS overall_avg
FROM books
WHERE price > (SELECT AVG(price) FROM books)
ORDER BY price DESC;
-- Expected: same 5 rows, overall_avg = 13.57 on each.

-- Good to know: a scalar subquery in a comparison must yield at most one row.
-- If it returned several rows MySQL would raise
--   ERROR 1242 (21000): Subquery returns more than 1 row
-- and if it returned zero rows the comparison becomes NULL (false), so no
-- rows come back.

-- ===========================================================================
-- Task 2: table subquery with IN - books by authors from a given country
-- ===========================================================================
-- The inner query returns a LIST of author ids (one column, many rows). IN
-- checks membership in that list. This replaces a join when all you need is
-- "the key is in this set" and you do not need the authors' columns.

SELECT title, price, author_id
FROM books
WHERE author_id IN (
    SELECT id FROM authors WHERE country = 'USA'
)
ORDER BY title;

-- Expected: 6 rows - books by Sanderson (3), Le Guin (4) and Jemisin (5)
-- +----------------------------+-------+-----------+
-- | title                      | price | author_id |
-- +----------------------------+-------+-----------+
-- | The Dispossessed           | 11.50 |         4 |
-- | The Fifth Season           | 15.00 |         5 |
-- | The Left Hand of Darkness  |  9.99 |         4 |
-- | The Lost Metal             | 16.50 |         3 |
-- | The Obelisk Gate           | 14.00 |         5 |
-- | Tress of the Emerald Sea   | 18.00 |         3 |
-- +----------------------------+-------+-----------+

-- Sanity check: the subquery alone returns the 3 USA author ids
SELECT id, name FROM authors WHERE country = 'USA';
-- Expected: 3 | Brandon Sanderson, 4 | Ursula K. Le Guin, 5 | N. K. Jemisin

-- Caveat: IN is safe with NULLs, but NOT IN is not - "WHERE author_id NOT IN
-- (subquery)" returns NO rows if the subquery produces even one NULL, because
-- "x <> NULL" is UNKNOWN rather than true. Prefer IN or add IS NOT NULL if
-- the set can contain NULLs.

-- ===========================================================================
-- Task 3: SELECT-list subquery - each book's price beside the overall average
-- ===========================================================================
-- A scalar subquery in the SELECT list produces a value for every output row.
-- Because this one is uncorrelated it is evaluated once, giving the same
-- constant average on every line - a computed column, not a group by.

SELECT
    title,
    price,
    (SELECT ROUND(AVG(price), 2) FROM books) AS overall_avg_price
FROM books
ORDER BY price DESC, title;

-- Expected: 10 rows
-- +----------------------------+-------+-------------------+
-- | title                      | price | overall_avg_price |
-- +----------------------------+-------+-------------------+
-- | Tress of the Emerald Sea   | 18.00 |             13.57 |
-- | The Lost Metal             | 16.50 |             13.57 |
-- | The Fifth Season           | 15.00 |             13.57 |
-- | Americanah                 | 14.50 |             13.57 |
-- | The Obelisk Gate           | 14.00 |             13.57 |
-- | Kafka on the Shore         | 13.25 |             13.57 |
-- | Half of a Yellow Sun       | 12.99 |             13.57 |
-- | The Dispossessed           | 11.50 |             13.57 |
-- | Norwegian Wood             | 10.00 |             13.57 |
-- | The Left Hand of Darkness  |  9.99 |             13.57 |
-- +----------------------------+-------+-------------------+

-- Same idea, but comparing each book to the average instead of just showing it:
SELECT
    title,
    price,
    ROUND(price - (SELECT AVG(price) FROM books), 2) AS difference_from_avg
FROM books
ORDER BY difference_from_avg DESC
LIMIT 3;

-- Expected: top 3 above average
-- +--------------------------+-------+--------------------+
-- | title                    | price | difference_from_avg|
-- +--------------------------+-------+--------------------+
-- | Tress of the Emerald Sea | 18.00 |               4.43 |
-- | The Lost Metal           | 16.50 |               2.93 |
-- | The Fifth Season         | 15.00 |               1.43 |
-- +--------------------------+-------+--------------------+
-- (18.00 - 13.573 = 4.427 -> 4.43, 16.50 - 13.573 = 2.927 -> 2.93,
--  15.00 - 13.573 = 1.427 -> 1.43)

-- ===========================================================================
-- Task 4: derived table (FROM-clause subquery) - avg price per author,
--         then filter the outer query by a chosen threshold
-- ===========================================================================
-- The FROM-clause subquery acts like a temporary table for the duration of the
-- query. It must be given an alias (pa = "per author"); MySQL rejects an
-- unaliased derived table with ERROR 1248.
--
-- Why a derived table here? The average is an aggregate, so it cannot be
-- filtered in WHERE before grouping. Computing it in the derived table makes
-- avg_price an ordinary column that the OUTER WHERE can filter (and lets us
-- join the author name on top). Threshold chosen: average price above 13.00.

SELECT
    a.name                    AS author_name,
    pa.book_count,
    ROUND(pa.avg_price, 2)    AS avg_price
FROM (
    SELECT
        author_id,
        COUNT(*)    AS book_count,
        AVG(price)  AS avg_price
    FROM books
    GROUP BY author_id
) AS pa
JOIN authors AS a ON a.id = pa.author_id
WHERE pa.avg_price > 13.00
ORDER BY pa.avg_price DESC;

-- Per-author averages for reference:
--   Adichie  (12.99 + 14.50) / 2 = 13.745
--   Murakami (10.00 + 13.25) / 2 = 11.625
--   Sanderson(18.00 + 16.50) / 2 = 17.250
--   Le Guin  ( 9.99 + 11.50) / 2 = 10.745
--   Jemisin  (15.00 + 14.00) / 2 = 14.500
--
-- Expected: 3 rows above 13.00 (Murakami and Le Guin filtered out)
-- +--------------------------+------------+-----------+
-- | author_name              | book_count | avg_price |
-- +--------------------------+------------+-----------+
-- | Brandon Sanderson        |          2 |     17.25 |
-- | N. K. Jemisin            |          2 |     14.50 |
-- | Chimamanda Ngozi Adichie |          2 |     13.75 |
-- +--------------------------+------------+-----------+

-- The filter is deliberately in the OUTER query. Try moving it inside the
-- derived table as "WHERE AVG(price) > 13.00" and MySQL raises
--   ERROR 1111 (HY000): Invalid use of group function
-- because WHERE still runs before grouping. HAVING inside the derived table
-- would work too, but then the threshold is buried in the subquery and you
-- cannot reuse the full per-author summary or filter on other outer columns.
