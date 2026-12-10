-- Assignment 2: Constraints — NOT NULL, UNIQUE, DEFAULT, CHECK (MySQL 8.4)
USE library_practice;

DROP TABLE IF EXISTS books;

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    status VARCHAR(20) NOT NULL DEFAULT 'unrated',
    author_id INT NOT NULL,
    price DECIMAL(8,2) NOT NULL DEFAULT 25.00,
    discount_price DECIMAL(8,2) NULL,
    CONSTRAINT chk_discount_lt_price CHECK (discount_price IS NULL OR discount_price < price) -- Stretch
);

-- Valid insert omitting status -> receives DEFAULT 'unrated'
INSERT INTO books (title, isbn, published_year, author_id, price, discount_price)
VALUES ('Fluent Python', '978-1492056355', 2022, 2, 50.00, 39.99);

SELECT id, title, status, price, discount_price FROM books;

-- Four deliberate single-constraint violations (+ Stretch) — expected MySQL 8.4 errors:
-- 1) UNIQUE violation (duplicate isbn):
-- INSERT INTO books (title, isbn, published_year, author_id) VALUES ('Copy', '978-1492056355', 2023, 2);
-- -> ERROR 1062 (23000): Duplicate entry '978-1492056355' for key 'books.isbn'

-- 2) NOT NULL violation (missing title):
-- INSERT INTO books (isbn, published_year, author_id) VALUES ('978-0000000001', 2020, 1);
-- -> ERROR 1364 (HY000): Field 'title' doesn't have a default value

-- 3) CHECK violation (published_year out of range):
-- INSERT INTO books (title, isbn, published_year, author_id) VALUES ('Ancient', '978-0000000002', 1200, 1);
-- -> ERROR 3819 (HY000): Check constraint 'books_chk_1' is violated.

-- 4) NOT NULL violation (author_id omitted):
-- INSERT INTO books (title, isbn, published_year) VALUES ('Orphan', '978-0000000003', 2021);
-- -> ERROR 1364 (HY000): Field 'author_id' doesn't have a default value

-- Stretch) Cross-column CHECK violation (discount_price >= price):
-- INSERT INTO books (title, isbn, published_year, author_id, price, discount_price)
-- VALUES ('Bad Discount', '978-0000000004', 2021, 1, 30.00, 35.00);
-- -> ERROR 3819 (HY000): Check constraint 'chk_discount_lt_price' is violated.

-- Reflection (Python validation + DB CHECK):
-- Having both matters when non-API writers (admin SQL fixes, CSV bulk imports, or another microservice)
-- write directly to MySQL — the DB constraint catches invalid data even when Flask is bypassed.
