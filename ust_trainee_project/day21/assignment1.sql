-- Assignment 1: INNER JOIN

SELECT
    b.title AS book_title,
    a.name AS author_name
FROM books AS b
INNER JOIN authors AS a
    ON b.author_id = a.id;


-- Create the reviews table.
CREATE TABLE IF NOT EXISTS reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    rating INT,
    CONSTRAINT fk_reviews_books
        FOREIGN KEY (book_id) REFERENCES books(id)
);


INSERT INTO reviews (book_id, rating)
SELECT b.id, 5
FROM books AS b
WHERE b.id = (SELECT MIN(id) FROM books)
  AND NOT EXISTS (
      SELECT 1
      FROM reviews AS r
      WHERE r.book_id = b.id
  );

INSERT INTO reviews (book_id, rating)
SELECT b.id, 4
FROM books AS b
WHERE b.id = (
    SELECT MIN(id)
    FROM books
    WHERE id > (SELECT MIN(id) FROM books)
)
AND NOT EXISTS (
    SELECT 1
    FROM reviews AS r
    WHERE r.book_id = b.id
);

SELECT
    b.id,
    b.title,
    COUNT(r.id) AS review_count
FROM books AS b
LEFT JOIN reviews AS r
    ON r.book_id = b.id
GROUP BY b.id, b.title
ORDER BY b.id;


SELECT
    a.name AS author_name,
    b.title AS book_title,
    r.rating AS review_rating
FROM authors AS a
INNER JOIN books AS b
    ON b.author_id = a.id
INNER JOIN reviews AS r
    ON r.book_id = b.id;

SELECT COUNT(*) AS book_count
FROM books;

SELECT COUNT(*) AS three_table_join_row_count
FROM authors AS a
INNER JOIN books AS b
    ON b.author_id = a.id
INNER JOIN reviews AS r
    ON r.book_id = b.id;

