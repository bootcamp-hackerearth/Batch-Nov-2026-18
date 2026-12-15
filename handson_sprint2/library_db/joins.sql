-- S2-T20 (W5D2): INNER JOIN, LEFT JOIN IS NULL, self-join, and 4-table report (MySQL 8.4)
USE library_db;

-- 1. List every loan with member and book details using INNER JOIN
SELECT
    l.id AS loan_id,
    m.name AS member_name,
    b.title AS book_title,
    l.loan_date,
    l.due_date,
    l.return_date
FROM loans AS l
INNER JOIN members AS m ON l.member_id = m.id
INNER JOIN books AS b ON l.book_id = b.id
ORDER BY l.id;

-- 2. Find members with zero loans using LEFT JOIN ... IS NULL
SELECT m.id, m.name AS member_without_loans, m.email
FROM members AS m
LEFT JOIN loans AS l ON l.member_id = m.id
WHERE l.id IS NULL;

-- 3. Find pairs of books written by the same author using a self-join
SELECT
    a.name AS author_name,
    b1.title AS first_book,
    b2.title AS second_book
FROM books AS b1
INNER JOIN books AS b2 ON b1.author_id = b2.author_id AND b1.id < b2.id
INNER JOIN authors AS a ON b1.author_id = a.id;

-- 4. Four-table report: author -> book -> loan -> member
SELECT
    a.name AS author_name,
    b.title AS book_title,
    m.name AS borrower_name,
    l.loan_date,
    l.due_date,
    CASE
        WHEN l.return_date IS NOT NULL THEN 'returned'
        WHEN l.due_date >= '2026-12-15' THEN 'on time'
        ELSE 'overdue'
    END AS status
FROM loans AS l
INNER JOIN books AS b ON l.book_id = b.id
INNER JOIN authors AS a ON b.author_id = a.id
INNER JOIN members AS m ON l.member_id = m.id
ORDER BY l.loan_date DESC;
