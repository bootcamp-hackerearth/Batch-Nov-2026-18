
-- =====================================================
-- DAY 22 - ASSIGNMENT 2
-- Topic: SAVEPOINT
-- Database: day22_library
-- Commands: START TRANSACTION, SAVEPOINT,
--           ROLLBACK TO SAVEPOINT, COMMIT
-- =====================================================

USE day22_library;


-- =====================================================
-- TASK 1: INSERT THREE BOOKS WITH SAVEPOINTS
-- =====================================================

-- Start transaction
START TRANSACTION;

-- Insert first book
INSERT INTO books (title, author_id, published_year, price)
VALUES ('The Alchemist', 1, 1988, 400.00);

-- Create savepoint after first successful insertion
SAVEPOINT after_book_1;


-- Insert second book
INSERT INTO books (title, author_id, published_year, price)
VALUES ('The Old Man and the Sea', 1, 1952, 350.00);

-- Create savepoint after second successful insertion
SAVEPOINT after_book_2;


-- Third insertion: deliberately cause an error
-- book_id = 1 already exists in the books table.
-- This will cause a duplicate PRIMARY KEY error.

INSERT INTO books
(book_id, title, author_id, published_year, price)
VALUES
(1, 'The Great Gatsby', 1, 1925, 300.00);


-- =====================================================
-- TASK 2: RECOVER USING SAVEPOINT
-- Execute the following commands AFTER the expected error
-- =====================================================

-- Roll back only the work after the second savepoint
ROLLBACK TO SAVEPOINT after_book_2;

-- The first and second books are still present
SELECT *
FROM books
WHERE title IN ('The Alchemist', 'The Old Man and the Sea');


-- Retry the third insertion with corrected values
INSERT INTO books (title, author_id, published_year, price)
VALUES ('The Great Gatsby', 1, 1925, 300.00);

-- Verify all three books before committing
SELECT *
FROM books
WHERE title IN (
    'The Alchemist',
    'The Old Man and the Sea',
    'The Great Gatsby'
);

-- Make all three insertions permanent
COMMIT;


-- Verify after COMMIT
SELECT *
FROM books
WHERE title IN (
    'The Alchemist',
    'The Old Man and the Sea',
    'The Great Gatsby'
);


-- =====================================================
-- STRETCH TASK: LAYERED SAVEPOINTS
-- Roll back to the FIRST savepoint
-- =====================================================

START TRANSACTION;

-- Insert first book
INSERT INTO books (title, author_id, published_year, price)
VALUES ('The Hobbit', 1, 1937, 450.00);

-- First savepoint
SAVEPOINT first_checkpoint;


-- Insert second book
INSERT INTO books (title, author_id, published_year, price)
VALUES ('The Lord of the Rings', 1, 1954, 600.00);

-- Second savepoint
SAVEPOINT second_checkpoint;


-- Insert third book
INSERT INTO books (title, author_id, published_year, price)
VALUES ('The Silmarillion', 1, 1977, 550.00);


-- Roll back to the FIRST savepoint
-- This discards the second and third book insertions.
ROLLBACK TO SAVEPOINT first_checkpoint;


-- Verify the first book still exists in the transaction
SELECT *
FROM books
WHERE title = 'The Hobbit';

-- Commit the surviving first insertion
COMMIT;


-- Verify the final result
SELECT *
FROM books
WHERE title IN (
    'The Hobbit',
    'The Lord of the Rings',
    'The Silmarillion'
);


-- =====================================================
-- REFLECTION
-- =====================================================

/*
1. Why is ROLLBACK TO SAVEPOINT different from ROLLBACK?

ROLLBACK TO SAVEPOINT undoes only the statements executed
after the specified savepoint. It does not end the transaction.

ROLLBACK undoes the entire transaction and ends it.

2. What specifically survives?

All successful changes made before the selected savepoint
survive as pending transaction changes.

They are not permanent until COMMIT is executed.

In our assignment, the first and second book insertions
survived the rollback to after_book_2.

In the stretch task, only The Hobbit survived because
we rolled back to first_checkpoint.

*/
