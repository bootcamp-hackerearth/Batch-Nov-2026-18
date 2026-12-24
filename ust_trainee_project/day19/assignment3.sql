DROP DATABASE IF EXISTS library_practice;
CREATE DATABASE library_practice;

USE library_practice;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    country VARCHAR(60)
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT NOT NULL,          -- already NOT NULL, so no need to add it again
    status VARCHAR(20) DEFAULT 'unrated'
);

INSERT INTO authors (name, country) VALUES ('George Orwell', 'United Kingdom'), ('Chinua Achebe', 'Nigeria');
INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('1984',              1949, '9780451524935', 1),
    ('Animal Farm',       1945, '9780451526342', 1),
    ('Things Fall Apart', 1958, '9780385474542', 2);

-- add the FOREIGN KEY: books.author_id must exist in authors.id
ALTER TABLE books
    ADD CONSTRAINT fk_books_author
    FOREIGN KEY (author_id) REFERENCES authors(id)
    ON DELETE RESTRICT;




-- insert a book whose author does not exist (author_id 999) -> rejected
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Ghost Book', 2000, '9780000000003', 999);
-- Output:
-- ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails (`library_practice`.`books`, CONSTRAINT `fk_books_author` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)





-- try to delete author 1, who still has books -> RESTRICT blocks it
DELETE FROM authors WHERE id = 1;
-- Output:
-- ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails (`library_practice`.`books`, CONSTRAINT `fk_books_author` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)

-- Confirming with SELECT
SELECT * FROM authors;
-- Output:
-- +----+---------------+----------------+
-- | id | name          | country        |
-- +----+---------------+----------------+
-- |  1 | George Orwell | United Kingdom |
-- |  2 | Chinua Achebe | Nigeria        |
-- +----+---------------+----------------+

SELECT id, title, author_id FROM books;
-- Output:
-- +----+-------------------+-----------+
-- | id | title             | author_id |
-- +----+-------------------+-----------+
-- |  1 | 1984              |         1 |
-- |  2 | Animal Farm       |         1 |
-- |  3 | Things Fall Apart |         2 |
-- +----+-------------------+-----------+
