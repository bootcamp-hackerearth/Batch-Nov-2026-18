-- Assignment 2: LEFT JOIN and RIGHT JOIN (MySQL 8.4)
USE library_practice;

-- 1. Rewrite books -> reviews as a LEFT JOIN so every book appears (reviewed or not)
SELECT b.title AS book_title, r.rating
FROM books AS b
LEFT JOIN reviews AS r ON r.book_id = b.id;
-- Row count is 6 (4 matched review rows + 2 unreviewed books with NULL rating),
-- unlike Assignment 1's INNER JOIN (4 rows) which dropped books 3 and 5.

-- 2. LEFT JOIN + IS NULL: find ONLY books with zero reviews
SELECT b.id, b.title AS unreviewed_book
FROM books AS b
LEFT JOIN reviews AS r ON r.book_id = b.id
WHERE r.id IS NULL;

-- 3. RIGHT JOIN vs equivalent LEFT JOIN with table order swapped
SELECT b.title AS book_title, r.rating
FROM reviews AS r
RIGHT JOIN books AS b ON r.book_id = b.id;

SELECT b.title AS book_title, r.rating
FROM books AS b
LEFT JOIN reviews AS r ON r.book_id = b.id;
-- Both queries return the exact same 6 rows (matching and unmatched books).

-- Stretch: chain LEFT JOIN across authors -> books -> reviews (including authors with 0 books)
INSERT INTO authors (name, country)
SELECT 'Sandi Metz', 'USA'
WHERE NOT EXISTS (SELECT 1 FROM authors WHERE name = 'Sandi Metz');

SELECT a.name AS author_name, b.title AS book_title, r.rating
FROM authors AS a
LEFT JOIN books AS b ON b.author_id = a.id
LEFT JOIN reviews AS r ON r.book_id = b.id;

-- Reflection:
-- Question: "Which books in the catalog still have zero reviews?"
-- INNER JOIN cannot answer this because unmatched books vanish; LEFT JOIN + WHERE r.id IS NULL
-- isolates them cleanly (books 3 and 5).

