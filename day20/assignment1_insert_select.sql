-- Assignment 1: INSERT and SELECT Basics (MySQL 8.4)
CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

-- Start from a clean Day 19 schema so scripts 1-4 run reliably in sequence.
DROP TABLE IF EXISTS books_shortlist;
DROP TABLE IF EXISTS books_copy;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(80) NOT NULL
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    status VARCHAR(30) NOT NULL DEFAULT 'unrated',
    author_id INT NOT NULL,
    price DECIMAL(8,2) NOT NULL DEFAULT 25.00,
    discount_price DECIMAL(8,2) NULL,
    CONSTRAINT chk_discount_lt_price CHECK (discount_price IS NULL OR discount_price < price),
    CONSTRAINT fk_books_author FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);

-- 1. Insert 3 authors individually
INSERT INTO authors (name, country) VALUES ('Martin Kleppmann', 'UK');
INSERT INTO authors (name, country) VALUES ('Luciano Ramalho', 'Brazil');
INSERT INTO authors (name, country) VALUES ('Andrew Hunt', 'USA');

-- Insert 5 books in ONE multi-row INSERT statement
INSERT INTO books (title, isbn, published_year, author_id, price, discount_price) VALUES
    ('The Pragmatic Programmer', '978-0201616224', 1999, 3, 45.00, NULL),
    ('Designing Data-Intensive Applications', '978-1449373320', 2017, 1, 55.00, 42.00),
    ('Effective Python', '978-0134853987', 2019, 3, 40.00, NULL),
    ('Fluent Python', '978-1492056355', 2022, 2, 50.00, 39.99),
    ('Data Engineering Notes', '978-1000000005', 2024, 1, 35.00, NULL);

-- 2. Three SELECT queries: explicit columns, computed/aliased, DISTINCT
SELECT id, title, published_year, price FROM books;
SELECT title, published_year, published_year > 2020 AS is_recent FROM books;
SELECT DISTINCT author_id FROM books;

-- 3. Populate books_shortlist using INSERT ... SELECT
CREATE TABLE books_shortlist LIKE books;
INSERT INTO books_shortlist
SELECT * FROM books WHERE published_year > 2020;

SELECT id, title, published_year FROM books_shortlist;

-- Stretch: omitting column names breaks after a schema change (ALTER TABLE adds a column):
-- INSERT INTO books VALUES (6, 'Oops Book', '978-0000000006', 2023, 'unrated', 1, 30.00);
-- -> ERROR 1136 (21S01): Column count doesn't match value count at row 1

-- Reflection (Multi-row INSERT):
-- Five separate INSERT statements pay 5 separate network round-trips and 5 autocommit disk flushes
-- instead of 1 batch round-trip and transaction, which slows imports dramatically at scale.
