-- start clean, create the database
DROP DATABASE IF EXISTS library_practice;
CREATE DATABASE library_practice;

USE library_practice;



-- TASK 1 : design and CREATE the two tables.
CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    country VARCHAR(60)
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200),
    published_year INT,
    isbn VARCHAR(20),
    author_id INT
);




-- TASK 2 : DESCRIBE both tables
DESCRIBE authors;

-- OUTPUT for DESCRIBE authors;
-- +---------+--------------+------+-----+---------+----------------+
-- | Field   | Type         | Null | Key | Default | Extra          |
-- +---------+--------------+------+-----+---------+----------------+
-- | id      | int          | NO   | PRI | NULL    | auto_increment |
-- | name    | varchar(100) | YES  |     | NULL    |                |
-- | country | varchar(60)  | YES  |     | NULL    |                |
-- +---------+--------------+------+-----+---------+----------------+


DESCRIBE books;

-- OUTPUT for DESCRIBE books;
-- +----------------+--------------+------+-----+---------+----------------+
-- | Field          | Type         | Null | Key | Default | Extra          |
-- +----------------+--------------+------+-----+---------+----------------+
-- | id             | int          | NO   | PRI | NULL    | auto_increment |
-- | title          | varchar(200) | YES  |     | NULL    |                |
-- | published_year | int          | YES  |     | NULL    |                |
-- | isbn           | varchar(20)  | YES  |     | NULL    |                |
-- | author_id      | int          | YES  |     | NULL    |                |
-- +----------------+--------------+------+-----+---------+----------------+




-- TASK 3 : insert 2 authors and 3 books, then SELECT *
INSERT INTO authors (name, country) VALUES
    ('George Orwell', 'United Kingdom'),
    ('Chinua Achebe', 'Nigeria');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('1984',              1949, '9780451524935', 1),
    ('Animal Farm',       1945, '9780451526342', 1),
    ('Things Fall Apart', 1958, '9780385474542', 2);

SELECT * FROM authors;
-- OUTPUT
-- +----+---------------+----------------+
-- | id | name          | country        |
-- +----+---------------+----------------+
-- |  1 | George Orwell | United Kingdom |
-- |  2 | Chinua Achebe | Nigeria        |
-- +----+---------------+----------------+

SELECT * FROM books;
-- OUTPUT
-- +----+-------------------+----------------+---------------+-----------+
-- | id | title             | published_year | isbn          | author_id |
-- +----+-------------------+----------------+---------------+-----------+
-- |  1 | 1984              |           1949 | 9780451524935 |         1 |
-- |  2 | Animal Farm       |           1945 | 9780451526342 |         1 |
-- |  3 | Things Fall Apart |           1958 | 9780385474542 |         2 |
-- +----+-------------------+----------------+---------------+-----------+