-- Assignment 3: Self-Join (MySQL 8.4)
USE library_practice;

-- 1. Add self-referencing foreign key mentor_id on authors
ALTER TABLE authors ADD COLUMN mentor_id INT NULL;
ALTER TABLE authors
    ADD CONSTRAINT fk_authors_mentor
    FOREIGN KEY (mentor_id) REFERENCES authors(id) ON DELETE SET NULL;

-- 2. Assign mentor relationships (Martin -> Luciano -> Andrew) and run self-join with two aliases
UPDATE authors SET mentor_id = 1 WHERE id = 2;
UPDATE authors SET mentor_id = 2 WHERE id = 3;

SELECT
    author.name AS author_name,
    mentor.name AS mentor_name
FROM authors AS author
LEFT JOIN authors AS mentor ON author.mentor_id = mentor.id;

-- 3. Deliberate self-join WITHOUT aliases (commented out so the script runs cleanly):
-- SELECT name, name FROM authors JOIN authors ON mentor_id = id;
-- Exact MySQL 8.4 error:
-- ERROR 1066 (42000): Not unique table/alias: 'authors'

-- Stretch: two-level self-join (author -> mentor -> mentor's mentor)
SELECT
    author.name AS author_name,
    mentor.name AS mentor_name,
    grand_mentor.name AS mentors_mentor
FROM authors AS author
LEFT JOIN authors AS mentor ON author.mentor_id = mentor.id
LEFT JOIN authors AS grand_mentor ON mentor.mentor_id = grand_mentor.id;

-- Reflection:
-- A self-join must use LEFT JOIN whenever mentor_id can be NULL because an INNER JOIN would
-- silently drop top-level authors who have no mentor (mentor_id IS NULL).

