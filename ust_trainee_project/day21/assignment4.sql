-- Assignment 4

-- TASK 1
SELECT COUNT(*) AS total_book_count
FROM books;

SELECT AVG(rating) AS average_review_rating
FROM reviews;

SELECT
    MIN(published_year) AS earliest_published_year,
    MAX(published_year) AS latest_published_year
FROM books;

SELECT SUM(rating) AS sum_of_review_ratings
FROM reviews;

SELECT
    COUNT(*) AS total_review_rows,
    COUNT(rating) AS reviews_with_non_null_rating
FROM reviews;

-- TASK 2
SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count,
    AVG(b.published_year) AS avg_published_year
FROM authors AS a
INNER JOIN books AS b
    ON b.author_id = a.id
GROUP BY a.id, a.name
ORDER BY a.name;



-- Correct version
SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count
FROM authors AS a
INNER JOIN books AS b
    ON b.author_id = a.id
GROUP BY a.id, a.name
HAVING COUNT(b.id) > 1
ORDER BY book_count DESC;



SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count,
    AVG(b.published_year) AS avg_published_year
FROM authors AS a
INNER JOIN books AS b
    ON b.author_id = a.id
WHERE b.published_year > 2000
GROUP BY a.id, a.name
HAVING COUNT(b.id) >= 2
ORDER BY book_count DESC;
