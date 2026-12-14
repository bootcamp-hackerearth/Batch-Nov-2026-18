-- Assignment 1: INNER JOIN (MySQL 8.4)
USE library_practice;

-- 1. Two-table INNER JOIN: each book title alongside its author's name
SELECT b.title AS book_title, a.name AS author_name
FROM books AS b
INNER JOIN authors AS a ON b.author_id = a.id;

-- 2. Create reviews table and add sample reviews (some books reviewed, some not)
DROP TABLE IF EXISTS reviews;
CREATE TABLE reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    rating INT NULL,
    CONSTRAINT fk_reviews_book FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE
);

INSERT INTO reviews (book_id, rating) VALUES
    (1, 5),
    (2, 5),
    (2, 4),
    (4, 5);

-- Three-table INNER JOIN: authors -> books -> reviews
SELECT a.name AS author_name, b.title AS book_title, r.rating
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
INNER JOIN reviews AS r ON r.book_id = b.id;

-- 3. Compare 3-table INNER JOIN count against COUNT(*) FROM books
SELECT COUNT(*) AS joined_row_count
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
INNER JOIN reviews AS r ON r.book_id = b.id;

SELECT COUNT(*) AS total_books FROM books;
-- Result: joined_row_count = 4, total_books = 5.
-- Unreviewed books (id 3, 5) are excluded, while book id 2 appears twice (2 reviews).

-- Stretch: check per book whether it has ANY reviews without using GROUP BY
SELECT
    b.title AS book_title,
    EXISTS (SELECT 1 FROM reviews AS r WHERE r.book_id = b.id) AS has_reviews
FROM books AS b;

-- Reflection:
-- INNER JOIN keeps only matching pairs across all joined tables, so books with zero reviews
-- are dropped (reducing the count) and books with multiple reviews appear once per review
-- (increasing the count), meaning the joined row count does not equal COUNT(*) FROM books.

