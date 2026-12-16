-- S2-T23 (W5D3): Scalar subquery, EXISTS, correlated subquery, and WITH CTE reports (MySQL 8.4)
USE library_db;

-- 1. Books borrowed more than average using a scalar subquery
SELECT b.id, b.title, COUNT(l.id) AS borrow_count
FROM books AS b
INNER JOIN loans AS l ON l.book_id = b.id
GROUP BY b.id, b.title
HAVING COUNT(l.id) > (
    SELECT AVG(cnt)
    FROM (SELECT COUNT(*) AS cnt FROM loans GROUP BY book_id) AS book_loans
);

-- 2. Members with at least one active loan (return_date IS NULL) using EXISTS
SELECT m.id, m.name, m.email
FROM members AS m
WHERE EXISTS (
    SELECT 1
    FROM loans AS l
    WHERE l.member_id = m.id AND l.return_date IS NULL
);

-- 3. Each member's latest loan using a correlated subquery
SELECT m.name AS member_name, b.title AS book_title, l1.loan_date, l1.due_date
FROM loans AS l1
INNER JOIN members AS m ON l1.member_id = m.id
INNER JOIN books AS b ON l1.book_id = b.id
WHERE l1.loan_date = (
    SELECT MAX(l2.loan_date)
    FROM loans AS l2
    WHERE l2.member_id = l1.member_id
)
ORDER BY l1.loan_date DESC;

-- 4a. CTE Report 1 (WITH): Authors whose average copies exceed overall average copies
WITH author_copies AS (
    SELECT author_id, AVG(copies_available) AS avg_copies
    FROM books
    GROUP BY author_id
)
SELECT a.name AS author_name, ROUND(ac.avg_copies, 2) AS avg_copies
FROM author_copies AS ac
INNER JOIN authors AS a ON ac.author_id = a.id
WHERE ac.avg_copies > (SELECT AVG(copies_available) FROM books);

-- 4b. CTE Report 2 (WITH): Member loan summary with active loan count
WITH member_stats AS (
    SELECT
        member_id,
        COUNT(*) AS total_loans,
        SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END) AS active_loans
    FROM loans
    GROUP BY member_id
)
SELECT m.name AS member_name, COALESCE(ms.total_loans, 0) AS total_loans, COALESCE(ms.active_loans, 0) AS active_loans
FROM members AS m
LEFT JOIN member_stats AS ms ON ms.member_id = m.id
ORDER BY total_loans DESC, m.name;
