-- Assignment 3: Foreign Keys and Referential Integrity (MySQL 8.4)
USE library_practice;

-- Re-seed clean rows if starting from an earlier run, then add FK constraint.
DELETE FROM books WHERE author_id NOT IN (SELECT id FROM authors);

ALTER TABLE books
    ADD CONSTRAINT fk_books_author
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT;
-- Justification: ON DELETE RESTRICT prevents accidentally deleting an author while their books
-- still exist in the catalogue; books must be reassigned or removed explicitly first.

-- 1) Invalid parent test -> fails FK check:
-- INSERT INTO books (title, isbn, published_year, author_id)
-- VALUES ('Ghost Book', '978-0000000099', 2024, 999);
-- -> ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails

-- 2) Delete parent with children -> blocked by ON DELETE RESTRICT (books survive):
-- DELETE FROM authors WHERE id = 2;
-- -> ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails
SELECT * FROM books;

-- Stretch: self-referencing FK on mentors (a mentor can have a mentor)
CREATE TABLE IF NOT EXISTS mentors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    mentor_id INT NULL,
    CONSTRAINT fk_mentor_parent
        FOREIGN KEY (mentor_id) REFERENCES mentors(id) ON DELETE SET NULL
);

INSERT INTO mentors (id, name, mentor_id) VALUES (1, 'Principal Engineer', NULL);
INSERT INTO mentors (id, name, mentor_id) VALUES (2, 'Senior Mentor', 1);
SELECT * FROM mentors;

-- Reflection (author->books vs trainee->submissions):
-- I chose RESTRICT for author->books because books remain part of library history, whereas Study Notes
-- Section 6 uses CASCADE for trainee->submissions since submissions have no meaning without their trainee.
