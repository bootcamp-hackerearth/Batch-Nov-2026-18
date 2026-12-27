
USE library_practice;

DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60) NOT NULL
);

-- ON DELETE RESTRICT justification:
--   In a library catalog, books are independent assets with ISBNs and inventory.
--   Deleting an author must never silently wipe their books from the system.
--   RESTRICT ensures deleting an author with existing books is blocked as an
--   explicit mistake; books must be handled deliberately before an author is removed.

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn CHAR(13) NOT NULL UNIQUE,
    status VARCHAR(20) NOT NULL DEFAULT 'unrated',
    author_id INT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);

-- Seed parent and child rows:
INSERT INTO authors (name, country) VALUES
    ('Chimamanda Ngozi Adichie', 'Nigeria');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Half of a Yellow Sun', 2006, '9780007200283', 1);

-- 1. Attempt to insert a book with a non-existent author_id (999):
-- INSERT INTO books (title, published_year, isbn, author_id)
-- VALUES ('Unknown Book', 2020, '9780000000000', 999);
-- ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails (`library_practice`.`books`, CONSTRAINT `books_ibfk_1` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)

-- 2. Attempt to delete an author who has books (blocked by RESTRICT):
-- DELETE FROM authors WHERE id = 1;
-- ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails (`library_practice`.`books`, CONSTRAINT `books_ibfk_1` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)

-- 3. Confirm books survived the attempted delete:
SELECT id, title, author_id FROM books;

-- Expected SELECT output (books survive intact):
-- +----+----------------------+-----------+
-- | id | title                | author_id |
-- +----+----------------------+-----------+
-- |  1 | Half of a Yellow Sun |         1 |
-- +----+----------------------+-----------+
