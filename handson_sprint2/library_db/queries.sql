-- S2-T14 (W4D5): Seed data, 10 SELECT queries, and rollback transaction (MySQL 8.4)
USE library_db;

INSERT INTO authors (name, country) VALUES
    ('Martin Kleppmann', 'UK'),
    ('Luciano Ramalho', 'Brazil'),
    ('Andrew Hunt', 'USA');

INSERT INTO books (title, isbn, published_year, copies_available, author_id) VALUES
    ('Designing Data-Intensive Applications', '978-1449373320', 2017, 3, 1),
    ('Streaming Systems Notes', '978-1491983874', 2018, 2, 1),
    ('Fluent Python', '978-1492056355', 2022, 4, 2),
    ('The Pragmatic Programmer', '978-0201616224', 1999, 1, 3),
    ('Effective Python', '978-0134853987', 2019, 2, 3);

INSERT INTO members (name, email, joined_date) VALUES
    ('Asha Nair', 'asha@library.local', '2026-01-10'),
    ('Ravi Menon', 'ravi@library.local', '2026-02-14'),
    ('Meera Das', 'meera@library.local', '2026-03-01'),
    ('Kiran Rao', 'kiran@library.local', '2026-04-05');

INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date) VALUES
    (1, 1, '2026-11-01', '2026-11-15', '2026-11-12'),  -- returned
    (3, 1, '2026-12-01', '2026-12-30', NULL),          -- on time
    (4, 2, '2026-11-10', '2026-11-24', NULL),          -- overdue
    (2, 2, '2026-12-05', '2026-12-25', NULL),          -- on time
    (5, 3, '2026-11-20', '2026-12-04', '2026-12-03');  -- returned

-- 10 SELECT queries:
-- 1. All books sorted newest first
SELECT id, title, published_year, copies_available FROM books ORDER BY published_year DESC;
-- 2. All authors from the UK or USA
SELECT id, name, country FROM authors WHERE country IN ('UK', 'USA');
-- 3. Books published after 2015 with at least 2 copies
SELECT title, published_year, copies_available FROM books WHERE published_year > 2015 AND copies_available >= 2;
-- 4. Books whose title mentions Python
SELECT id, title FROM books WHERE title LIKE '%Python%';
-- 5. Members who joined after Feb 2026
SELECT name, email, joined_date FROM members WHERE joined_date > '2026-02-01';
-- 6. All active (unreturned) loans
SELECT id, book_id, member_id, due_date FROM loans WHERE return_date IS NULL;
-- 7. All returned loans
SELECT id, book_id, member_id, return_date FROM loans WHERE return_date IS NOT NULL;
-- 8. Distinct author IDs present in books
SELECT DISTINCT author_id FROM books;
-- 9. Top 3 newest books (pagination page 1)
SELECT id, title, published_year FROM books ORDER BY published_year DESC LIMIT 3 OFFSET 0;
-- 10. Overdue unreturned loans relative to 2026-12-15
SELECT id, book_id, member_id, due_date FROM loans WHERE return_date IS NULL AND due_date < '2026-12-15';

-- Loan transaction rolled back after a forced constraint check:
SELECT COUNT(*) AS loans_before, (SELECT copies_available FROM books WHERE id = 4) AS copies_before FROM loans;

START TRANSACTION;
UPDATE books SET copies_available = copies_available - 1 WHERE id = 4;
-- Forced invalid loan (due_date < loan_date violates chk_due_after_loan):
-- INSERT INTO loans (book_id, member_id, loan_date, due_date) VALUES (4, 4, '2026-12-15', '2026-12-01');
ROLLBACK;

SELECT COUNT(*) AS loans_after, (SELECT copies_available FROM books WHERE id = 4) AS copies_after FROM loans;
