
-- =====================================================
-- DAY 22 - ASSIGNMENT 1
-- Topic: SQL Transactions (TCL)
-- Database: day22_library
-- Commands: START TRANSACTION, COMMIT, ROLLBACK
-- =====================================================

USE day22_library;


-- =====================================================
-- TASK 1: INSERT AUTHOR AND BOOK USING TRANSACTION
-- =====================================================

-- Start a new transaction
START TRANSACTION;

-- Step 1: Insert a new author
INSERT INTO authors (author_name, country)
VALUES ('Agatha Christie', 'United Kingdom');

-- Store the newly generated author ID
SET @new_author_id = LAST_INSERT_ID();

-- Step 2: Insert the author's first book
INSERT INTO books (title, author_id, published_year, price)
VALUES ('Murder on the Orient Express',
        @new_author_id,
        1934,
        450.00);

-- Step 3: Verify the inserted author
SELECT *
FROM authors
WHERE author_id = @new_author_id;

-- Step 4: Verify the inserted book
SELECT *
FROM books
WHERE author_id = @new_author_id;

-- Step 5: Make both insertions permanent
COMMIT;

-- Verify after COMMIT
SELECT * FROM authors;
SELECT * FROM books;


-- =====================================================
-- TASK 2: UPDATE MULTIPLE ROWS AND ROLLBACK
-- =====================================================

-- Step 1: Check original book prices
SELECT book_id, title, price
FROM books;

-- Step 2: Start transaction
START TRANSACTION;

-- Step 3: Increase every book's price by Rs. 100
UPDATE books
SET price = price + 100;

-- Step 4: Verify updated prices INSIDE transaction
SELECT book_id, title, price
FROM books;

-- Step 5: Undo the price changes
ROLLBACK;

-- Step 6: Verify original prices are restored
SELECT book_id, title, price
FROM books;


-- =====================================================
-- STRETCH TASK: THREE RELATED INSERTS
-- Deliberately violate a PRIMARY KEY constraint
-- =====================================================

START TRANSACTION;

-- Insert a new author
INSERT INTO authors (author_name, country)
VALUES ('Dan Brown', 'United States');

SET @dan_brown_id = LAST_INSERT_ID();

-- First related book insertion
INSERT INTO books (title, author_id, published_year, price)
VALUES ('The Da Vinci Code', @dan_brown_id, 2003, 550.00);

-- Second related book insertion
INSERT INTO books (title, author_id, published_year, price)
VALUES ('Angels and Demons', @dan_brown_id, 2000, 500.00);

-- THIRD INSERT: DELIBERATE ERROR
-- book_id = 1 already exists.
-- This causes a duplicate PRIMARY KEY error.

INSERT INTO books
(book_id, title, author_id, published_year, price)
VALUES
(1, 'Intentional Error Book', @dan_brown_id, 2020, 400.00);

-- After the expected error, execute this command:
-- It removes the author and both successful book inserts.

ROLLBACK;

-- Verify that Dan Brown was not saved
SELECT *
FROM authors
WHERE author_name = 'Dan Brown';

-- Verify that neither book was saved
SELECT *
FROM books
WHERE title IN ('The Da Vinci Code', 'Angels and Demons');


-- =====================================================
-- REFLECTION
-- =====================================================

/*
1. What does a transaction change about the fear of UPDATE?

A transaction allows us to test UPDATE statements safely.
We can start a transaction, perform the update, and inspect
the results using SELECT.

If the result is incorrect, ROLLBACK restores the original data.
If the result is correct, COMMIT makes the changes permanent.

2. What does a transaction NOT change?

Transactions do not eliminate the need to write correct SQL.
We must still use proper WHERE conditions, verify affected rows,
and understand the changes before committing.

ROLLBACK cannot undo changes after COMMIT.
*/
