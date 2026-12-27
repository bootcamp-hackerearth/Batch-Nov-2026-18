
USE library_practice;

-- ===========================================================================
-- Task 1: Evolve a live schema (ALTER without losing data)
-- ===========================================================================

-- 1a. ALTER to add a publisher column. Existing rows keep all their values;
--     the new column is NULLable so it can be populated later.
ALTER TABLE books ADD COLUMN publisher VARCHAR(100);
DESCRIBE books;

-- 1b. MODIFY an existing column's type/length (widen title to 300). This is a
--     metadata-only change for the existing rows, so nothing is lost.
ALTER TABLE books MODIFY COLUMN title VARCHAR(300);
DESCRIBE books;

-- 1c. DROP the publisher column added in 1a (practice step). The column
--     disappears, but all other rows/columns survive.
ALTER TABLE books DROP COLUMN publisher;
DESCRIBE books;

-- 1d. Two indexes, each justified:

-- FK column: MySQL already auto-creates this because of the FOREIGN KEY
--     clause, but we state it explicitly per Section 5.3 - a foreign key
--     column is ALWAYS worth indexing. Joins from books to authors use it.
CREATE INDEX idx_books_author_id ON books(author_id);

-- Frequently filtered column: queries filter books by isbn all the time, so
--     index it. An index is like a book's index: fast lookups cost a little
--     extra space and slightly slower writes.
CREATE INDEX idx_books_title ON books(title);

SHOW INDEX FROM books;

-- ===========================================================================
-- Task 2: Design a schema from a written brief
-- ===========================================================================
-- Brief: "A gym management system with members, trainers, and class bookings
--         - each booking is one member attending one trainer's class at a
--         specific date and time."

DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS classes;
DROP TABLE IF EXISTS trainers;
DROP TABLE IF EXISTS members;

CREATE TABLE members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE trainers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    specialty VARCHAR(100) NOT NULL
);

CREATE TABLE classes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    trainer_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    scheduled_at DATETIME NOT NULL,
    FOREIGN KEY (trainer_id) REFERENCES trainers(id) ON DELETE RESTRICT
);

CREATE TABLE bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    class_id INT NOT NULL,
    booked_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE,
    FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE RESTRICT,
    UNIQUE (member_id, class_id)
);

CREATE INDEX idx_bookings_class_id ON bookings(class_id);
CREATE INDEX idx_bookings_member_id ON bookings(member_id);

DESCRIBE members;
DESCRIBE trainers;
DESCRIBE classes;
DESCRIBE bookings;

-- ===========================================================================
-- Design note (one paragraph)
-- ===========================================================================
-- Primary key strategy: every table uses a surrogate auto-increment INT
-- primary key. Member email and the (member_id, class_id) pair stay unique
-- via UNIQUE constraints, but a single-column integer key keeps all foreign
-- keys compact and stable even if an email or a class is renamed. The
-- riskiest ON DELETE decision is classes...classes ON DELETE RESTRICT:
-- deleting a trainer is blocked while they still own classes, which protects
-- the schedule from accidental loss; bookings reference the same class with
-- RESTRICT too, so a class cannot be removed while it still has bookings.
-- Members are different: a member's bookings are meaningless once the member
-- is gone, so bookings.member_id uses ON DELETE CASCADE to clean them up
-- automatically, and trainer deletions are guarded by RESTRICT at the classes
-- level above them.
