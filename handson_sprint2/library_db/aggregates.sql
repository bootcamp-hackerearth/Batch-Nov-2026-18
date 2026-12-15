-- S2-T17 (W5D1): 10 documented aggregation, GROUP BY, HAVING, and CASE queries (MySQL 8.4)
USE library_db;

-- 1. Total book titles and total available physical copies
SELECT COUNT(*) AS total_titles, SUM(copies_available) AS total_copies FROM books;

-- 2. Total registered library members and earliest/latest join dates
SELECT COUNT(*) AS total_members, MIN(joined_date) AS first_joined, MAX(joined_date) AS latest_joined FROM members;

-- 3. Loan summary statistics (total, active, returned)
SELECT
    COUNT(*) AS total_loans,
    COUNT(return_date) AS returned_loans,
    SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END) AS active_loans
FROM loans;

-- 4. Oldest, newest, and average publication year of catalog books
SELECT MIN(published_year) AS earliest_year, MAX(published_year) AS latest_year, ROUND(AVG(published_year), 1) AS avg_year FROM books;

-- 5. Group books by author (titles and total copies per author)
SELECT a.name AS author_name, COUNT(b.id) AS book_count, SUM(b.copies_available) AS total_copies
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
GROUP BY a.id, a.name;

-- 6. Group members by loan count (including members with 0 loans)
SELECT m.name AS member_name, COUNT(l.id) AS loan_count
FROM members AS m
LEFT JOIN loans AS l ON l.member_id = m.id
GROUP BY m.id, m.name
ORDER BY loan_count DESC, m.name;

-- 7. Members with more than 1 loan using HAVING
SELECT m.name AS member_name, COUNT(l.id) AS loan_count
FROM members AS m
INNER JOIN loans AS l ON l.member_id = m.id
GROUP BY m.id, m.name
HAVING COUNT(l.id) > 1;

-- 8. Classify every loan as returned, on time, or overdue using CASE
SELECT
    l.id AS loan_id,
    b.title AS book_title,
    l.due_date,
    l.return_date,
    CASE
        WHEN l.return_date IS NOT NULL THEN 'returned'
        WHEN l.due_date >= '2026-12-15' THEN 'on time'
        ELSE 'overdue'
    END AS loan_status
FROM loans AS l
INNER JOIN books AS b ON l.book_id = b.id;

-- 9. Count loans per CASE status bucket
SELECT
    CASE
        WHEN return_date IS NOT NULL THEN 'returned'
        WHEN due_date >= '2026-12-15' THEN 'on time'
        ELSE 'overdue'
    END AS loan_status,
    COUNT(*) AS status_count
FROM loans
GROUP BY loan_status;

-- 10. Authors whose catalog averages more than 2 copies per title (GROUP BY + HAVING)
SELECT a.name AS author_name, ROUND(AVG(b.copies_available), 2) AS avg_copies
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
GROUP BY a.id, a.name
HAVING AVG(b.copies_available) > 2;
