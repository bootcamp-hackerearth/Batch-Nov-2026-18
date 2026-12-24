-- LEFT JOIN and RIGHT JOIN

SELECT
    b.title AS book_title,
    r.rating AS review_rating
FROM books AS b
LEFT JOIN reviews AS r
    ON r.book_id = b.id
ORDER BY b.id, r.id;

SELECT COUNT(*) AS left_join_row_count
FROM books AS b
LEFT JOIN reviews AS r
    ON r.book_id = b.id;

SELECT COUNT(*) AS inner_join_row_count
FROM books AS b
INNER JOIN reviews AS r
    ON r.book_id = b.id;


SELECT
    b.id,
    b.title
FROM books AS b
LEFT JOIN reviews AS r
    ON r.book_id = b.id
WHERE r.id IS NULL
ORDER BY b.id;


SELECT
    b.id,
    b.title,
    r.rating
FROM reviews AS r
RIGHT JOIN books AS b
    ON r.book_id = b.id
ORDER BY b.id, r.id;

SELECT
    b.id,
    b.title,
    r.rating
FROM books AS b
LEFT JOIN reviews AS r
    ON r.book_id = b.id
ORDER BY b.id, r.id;
