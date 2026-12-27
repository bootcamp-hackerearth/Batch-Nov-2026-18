
USE library_practice;

-- Recreate the Day 19/20 authors/books schema so this script is self-contained.
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60) NOT NULL
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    published_year INT NOT NULL,
    isbn CHAR(13) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);

INSERT INTO authors (name, country) VALUES
    ('Chimamanda Ngozi Adichie', 'Nigeria'),
    ('Haruki Murakami', 'Japan'),
    ('Brandon Sanderson', 'USA'),
    ('Ursula K. Le Guin', 'USA'),
    ('N. K. Jemisin', 'USA');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Half of a Yellow Sun',     2006, '9780007200283', 1),
    ('Americanah',               2013, '9780307271082', 1),
    ('Norwegian Wood',           1987, '9780375704024', 2),
    ('Tress of the Emerald Sea', 2023, '9781250899668', 3),
    ('The Lost Metal',           2022, '9780765377085', 3);

-- ===========================================================================
-- Task 1: self-referencing foreign key - authors.mentor_id -> authors.id
-- ===========================================================================
-- NULL means "no mentor recorded", so the column must be nullable: every
-- chain of mentors has to end somewhere. ON DELETE SET NULL is the safe
-- choice for an optional relationship - deleting a mentor should not delete
-- or block their proteges, it should just clear the pointer.

ALTER TABLE authors
    ADD COLUMN mentor_id INT NULL,
    ADD CONSTRAINT fk_authors_mentor
        FOREIGN KEY (mentor_id) REFERENCES authors(id) ON DELETE SET NULL;

DESCRIBE authors;

-- Expected:
-- +-----------+--------------+------+-----+---------+----------------+
-- | Field     | Type         | Null | Key | Default | Extra          |
-- +-----------+--------------+------+-----+---------+----------------+
-- | id        | int          | NO   | PRI | NULL    | auto_increment |
-- | name      | varchar(100) | NO   |     | NULL    |                |
-- | country   | varchar(60)  | NO   |     | NULL    |                |
-- | mentor_id | int          | YES  | MUL | NULL    |                |
-- +-----------+--------------+------+-----+---------+----------------+

-- ===========================================================================
-- Task 2: assign mentor relationships, then self-join with two aliases
-- ===========================================================================
-- Illustrative influence links, not real-world claims.
UPDATE authors SET mentor_id = 4 WHERE id = 3;  -- Sanderson -> Le Guin
UPDATE authors SET mentor_id = 4 WHERE id = 5;  -- Jemisin   -> Le Guin

SELECT id, name, mentor_id FROM authors ORDER BY id;

-- Expected:
-- +----+---------------------------+-----------+
-- | id | name                      | mentor_id |
-- +----+---------------------------+-----------+
-- | 1  | Chimamanda Ngozi Adichie  | NULL      |
-- | 2  | Haruki Murakami           | NULL      |
-- | 3  | Brandon Sanderson         | 4         |
-- | 4  | Ursula K. Le Guin         | NULL      |
-- | 5  | N. K. Jemisin             | 4         |
-- +----+---------------------------+-----------+

-- The self-join: the same table appears twice, so each copy needs its own
-- alias. "a" is the author being described ("protege"), "m" is the mentor.
-- LEFT JOIN keeps proteges whose mentor_id is NULL (or points at nothing);
-- an INNER JOIN would silently list only the mentored authors.
SELECT
    a.name AS author_name,
    m.name AS mentor_name
FROM authors AS a
LEFT JOIN authors AS m ON a.mentor_id = m.id
ORDER BY a.name;

-- Expected: 5 rows - every author, with NULL mentor where there is none
-- +---------------------------+---------------------------+
-- | author_name               | mentor_name               |
-- +---------------------------+---------------------------+
-- | Brandon Sanderson         | Ursula K. Le Guin         |
-- | Chimamanda Ngozi Adichie  | NULL                      |
-- | Haruki Murakami           | NULL                      |
-- | N. K. Jemisin             | Ursula K. Le Guin         |
-- | Ursula K. Le Guin         | NULL                      |
-- +---------------------------+---------------------------+

-- For contrast, the INNER JOIN version lists only the two mentored authors:
SELECT
    a.name AS author_name,
    m.name AS mentor_name
FROM authors AS a
INNER JOIN authors AS m ON a.mentor_id = m.id
ORDER BY a.name;

-- Expected: 2 rows (Sanderson, Jemisin)

-- ===========================================================================
-- Task 3: the same query WITHOUT aliases - MySQL's exact error
-- ===========================================================================

-- SELECT
--     authors.name AS author_name,
--     authors.name AS mentor_name
-- FROM authors
-- LEFT JOIN authors ON authors.mentor_id = authors.id;

-- ERROR 1066 (42000): Not unique table/alias: 'authors'

-- MySQL rejects it before it ever plans the query: with "authors" named twice
-- in FROM, the name "authors" no longer identifies exactly one row source, so
-- every column reference is ambiguous ("which authors?"). It is not a
-- typo-level warning - it is a hard error, and no result set is produced.

-- Adding the aliases back makes each reference unambiguous and the query runs:
SELECT
    a.name AS author_name,
    m.name AS mentor_name
FROM authors AS a
LEFT JOIN authors AS m ON a.mentor_id = m.id
WHERE a.mentor_id IS NOT NULL
ORDER BY a.name;

-- Expected: 2 rows - proving the corrected query executes
-- +-------------------+-------------------+
-- | author_name       | mentor_name       |
-- +-------------------+-------------------+
-- | Brandon Sanderson | Ursula K. Le Guin |
-- | N. K. Jemisin     | Ursula K. Le Guin |
-- +-------------------+-------------------+

-- ===========================================================================
-- Optional check: ON DELETE SET NULL in action
-- ===========================================================================
-- Deleting the mentor must not delete the proteges; it clears mentor_id.
-- Wrapped in a transaction and rolled back so the data above stays intact.

START TRANSACTION;

DELETE FROM authors WHERE id = 4;

SELECT id, name, mentor_id FROM authors ORDER BY id;
-- Expected: Sanderson and Jemisin still present, mentor_id now NULL for both.

ROLLBACK;

SELECT COUNT(*) AS authors_after_rollback FROM authors;  -- Expected: 5
SELECT COUNT(*) AS still_mentored FROM authors WHERE mentor_id IS NOT NULL;
-- Expected: 2 - the rollback restored the relationships.

-- Note: ON DELETE SET NULL only updates rows; it never cascades a delete, so
-- the FK on books (ON DELETE RESTRICT) would still block deleting an author
-- who has books. That is why the demo deletes Le Guin, who has none.
