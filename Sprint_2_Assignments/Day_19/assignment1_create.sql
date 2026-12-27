
CREATE DATABASE library_practice;
USE library_practice;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60) NOT NULL
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    published_year INT NOT NULL,
    isbn CHAR(13) NOT NULL,
    author_id INT NOT NULL
);

-- VARCHAR vs TEXT:
--   authors.country VARCHAR(60) - country names are short and bounded, so a
--     length-limited VARCHAR is enough. TEXT is for long, unbounded text.
--   books.title VARCHAR(255) - a title is short text with a real maximum.
--     TEXT would allow arbitrarily long descriptions that a title never needs. 

DESCRIBE authors;
DESCRIBE books;

SELECT * FROM authors;
SELECT * FROM books;

-- DESCRIBE output:
--
-- mysql> DESCRIBE authors;
-- +---------+--------------+------+-----+---------+----------------+
-- | Field   | Type         | Null | Key | Default | Extra          |
-- +---------+--------------+------+-----+---------+----------------+
-- | id      | int          | NO   | PRI | NULL    | auto_increment |
-- | name    | varchar(100) | NO   |     | NULL    |                |
-- | country | varchar(60)  | NO   |     | NULL    |                |
-- +---------+--------------+------+-----+---------+----------------+
--
-- mysql> DESCRIBE books;
-- +----------------+--------------+------+-----+---------+----------------+
-- | Field          | Type         | Null | Key | Default | Extra          |
-- +----------------+--------------+------+-----+---------+----------------+
-- | id             | int          | NO   | PRI | NULL    | auto_increment |
-- | title          | varchar(255) | NO   |     | NULL    |                |
-- | published_year | int          | NO   |     | NULL    |                |
-- | isbn           | char(13)     | NO   |     | NULL    |                |
-- | author_id      | int          | NO   |     | NULL    |                |
-- +----------------+--------------+------+-----+---------+----------------+

INSERT INTO authors (name, country) VALUES
    ('Chimamanda Ngozi Adichie', 'Nigeria'),
    ('Haruki Murakami', 'Japan');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Half of a Yellow Sun', 2006, '9780007200283', 1),
    ('Norwegian Wood',       1987, '9780375704024', 2),
    ('Kafka on the Shore',   2002, '9781400079278', 2);
    
SELECT * FROM authors;
SELECT * FROM books;
