-- S2-T11 (W4D4): library_db DDL with keys, UNIQUE, and CHECK constraints (MySQL 8.4)
CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS members;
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
    copies_available INT NOT NULL DEFAULT 1 CHECK (copies_available >= 0),
    author_id INT NOT NULL,
    CONSTRAINT fk_books_author FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);

CREATE TABLE members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    joined_date DATE NOT NULL
);

CREATE TABLE loans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loan_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE NULL,
    CONSTRAINT chk_due_after_loan CHECK (due_date >= loan_date),
    CONSTRAINT chk_return_after_loan CHECK (return_date IS NULL OR return_date >= loan_date),
    CONSTRAINT fk_loans_book FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE RESTRICT,
    CONSTRAINT fk_loans_member FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE RESTRICT
);

-- Invalid insert tests (run individually to verify constraints):
-- Duplicate ISBN -> ERROR 1062 (23000): Duplicate entry '...' for key 'books.isbn'
-- Negative copies -> ERROR 3819 (HY000): Check constraint 'books_chk_2' is violated.
-- Due before loan -> ERROR 3819 (HY000): Check constraint 'chk_due_after_loan' is violated.
