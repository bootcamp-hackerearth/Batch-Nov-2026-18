-- UPDATE and DELETE, safely
DROP DATABASE IF EXISTS library_practice;
CREATE DATABASE library_practice;

USE library_practice;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60)
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'unrated',
    publisher VARCHAR(100),                              -- nullable on purpose
    price DECIMAL(6,2) NOT NULL DEFAULT 0.00 CHECK (price >= 0),
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);

INSERT INTO authors (name, country) VALUES
    ('Chimamanda Ngozi Adichie', 'Nigeria'),
    ('Haruki Murakami',          'Japan'),
    ('Margaret Atwood',          'Canada'),
    ('Chinua Achebe',            'Nigeria'),
    ('Toni Morrison',            'United States');

INSERT INTO books (title, published_year, isbn, author_id, publisher, price) VALUES
    ('Half of a Yellow Sun',             2006, '9781400095209', 1, 'Anchor',        14.99),
    ('Americanah',                       2013, '9780307455925', 1, 'Anchor',        16.50),
    ('Dear Ijeawele',                    2017, '9781524733155', 1, 'Knopf',         15.00),
    ('Notes on Grief',                   2021, '9780593318126', 1, 'Knopf',         18.00),
    ('Norwegian Wood',                   1987, '9780375704024', 2, NULL,            13.25),
    ('Kafka on the Shore',               2002, '9781400079278', 2, 'Vintage',       15.75),
    ('Killing Commendatore',             2017, '9780525521112', 2, 'Knopf',         19.50),
    ('The City and Its Uncertain Walls', 2023, '9780593536315', 2, NULL,            28.00),
    ('The Handmaid''s Tale',             1985, '9780385490818', 3, 'Anchor',        12.99),
    ('The Testaments',                   2019, '9780385543781', 3, 'Nan A. Talese', 19.99),
    ('Burning Questions',                2022, '9780593311967', 3, NULL,            17.00),
    ('Things Fall Apart',                1958, '9780385474542', 4, 'Anchor',        12.50),
    ('Beloved',                          1987, '9781400033416', 5, 'Vintage',       14.50);


SELECT id, title, price FROM books WHERE id = 2;
-- Output:
-- +----+------------+-------+
-- | id | title      | price |
-- +----+------------+-------+
-- |  2 | Americanah | 16.50 |
-- +----+------------+-------+

UPDATE books SET price = 17.99 WHERE id = 2;
SELECT ROW_COUNT() AS rows_changed;
-- Output:
-- +--------------+
-- | rows_changed |
-- +--------------+
-- |            1 |
-- +--------------+

SELECT id, title, price FROM books WHERE id = 2;
-- Output:
-- +----+------------+-------+
-- | id | title      | price |
-- +----+------------+-------+
-- |  2 | Americanah | 17.99 |
-- +----+------------+-------+


SELECT id, title, publisher, status FROM books WHERE id = 5;
-- Output:
-- +----+----------------+-----------+---------+
-- | id | title          | publisher | status  |
-- +----+----------------+-----------+---------+
-- |  5 | Norwegian Wood | NULL      | unrated |
-- +----+----------------+-----------+---------+

UPDATE books SET publisher = 'Penguin Books', status = 'read' WHERE id = 5;
SELECT ROW_COUNT() AS rows_changed;
-- Output:
-- +--------------+
-- | rows_changed |
-- +--------------+
-- |            1 |
-- +--------------+

SELECT id, title, publisher, status FROM books WHERE id = 5;
-- Output:
-- +----+----------------+---------------+--------+
-- | id | title          | publisher     | status |
-- +----+----------------+---------------+--------+
-- |  5 | Norwegian Wood | Penguin Books | read   |
-- +----+----------------+---------------+--------+

SELECT id, title, published_year, price FROM books WHERE published_year < 1990;
-- Output:
-- +----+---------------------+----------------+-------+
-- | id | title               | published_year | price |
-- +----+---------------------+----------------+-------+
-- |  5 | Norwegian Wood      |           1987 | 13.25 |
-- |  9 | The Handmaid's Tale |           1985 | 12.99 |
-- | 12 | Things Fall Apart   |           1958 | 12.50 |
-- | 13 | Beloved             |           1987 | 14.50 |
-- +----+---------------------+----------------+-------+

UPDATE books SET price = ROUND(price * 1.10, 2) WHERE published_year < 1990;
SELECT ROW_COUNT() AS rows_changed;
-- Output:
-- +--------------+
-- | rows_changed |
-- +--------------+
-- |            4 |
-- +--------------+

SELECT id, title, published_year, price FROM books WHERE published_year < 1990;
-- Output:
-- +----+---------------------+----------------+-------+
-- | id | title               | published_year | price |
-- +----+---------------------+----------------+-------+
-- |  5 | Norwegian Wood      |           1987 | 14.58 |
-- |  9 | The Handmaid's Tale |           1985 | 14.29 |
-- | 12 | Things Fall Apart   |           1958 | 13.75 |
-- | 13 | Beloved             |           1987 | 15.95 |
-- +----+---------------------+----------------+-------+


CREATE TABLE books_copy LIKE books;
INSERT INTO books_copy (id, title, published_year, isbn, author_id, status, publisher, price)
SELECT id, title, published_year, isbn, author_id, status, publisher, price FROM books;

SELECT id, title, price FROM books_copy ORDER BY id LIMIT 3;
-- Output:
-- +----+----------------------+-------+
-- | id | title                | price |
-- +----+----------------------+-------+
-- |  1 | Half of a Yellow Sun | 14.99 |
-- |  2 | Americanah           | 17.99 |
-- |  3 | Dear Ijeawele        | 15.00 |
-- +----+----------------------+-------+

UPDATE books_copy SET price = 0;
SELECT ROW_COUNT() AS rows_changed;
-- Output:
-- +--------------+
-- | rows_changed |
-- +--------------+
-- |           13 |
-- +--------------+

SELECT id, title, price FROM books_copy ORDER BY id LIMIT 3;
-- Output:
-- +----+----------------------+-------+
-- | id | title                | price |
-- +----+----------------------+-------+
-- |  1 | Half of a Yellow Sun |  0.00 |
-- |  2 | Americanah           |  0.00 |
-- |  3 | Dear Ijeawele        |  0.00 |
-- +----+----------------------+-------+

TRUNCATE TABLE books_copy;
INSERT INTO books_copy (id, title, published_year, isbn, author_id, status, publisher, price)
SELECT id, title, published_year, isbn, author_id, status, publisher, price FROM books;

SELECT id, title, price FROM books_copy ORDER BY id LIMIT 3;
-- Output:
-- +----+----------------------+-------+
-- | id | title                | price |
-- +----+----------------------+-------+
-- |  1 | Half of a Yellow Sun | 14.99 |
-- |  2 | Americanah           | 17.99 |
-- |  3 | Dear Ijeawele        | 15.00 |
-- +----+----------------------+-------+

SELECT id, title, price FROM books ORDER BY id LIMIT 3;
-- Output:
-- +----+----------------------+-------+
-- | id | title                | price |
-- +----+----------------------+-------+
-- |  1 | Half of a Yellow Sun | 14.99 |
-- |  2 | Americanah           | 17.99 |
-- |  3 | Dear Ijeawele        | 15.00 |
-- +----+----------------------+-------+

DROP TABLE books_copy;




-- TASK 2

SELECT id, title, published_year, publisher FROM books WHERE publisher IS NULL AND published_year > 2020;
-- Output:
-- +----+----------------------------------+----------------+-----------+
-- | id | title                            | published_year | publisher |
-- +----+----------------------------------+----------------+-----------+
-- |  8 | The City and Its Uncertain Walls |           2023 | NULL      |
-- | 11 | Burning Questions                |           2022 | NULL      |
-- +----+----------------------------------+----------------+-----------+

DELETE FROM books WHERE publisher IS NULL AND published_year > 2020;
SELECT ROW_COUNT() AS rows_deleted;
-- Output:
-- +--------------+
-- | rows_deleted |
-- +--------------+
-- |            2 |
-- +--------------+

SELECT id, title, published_year, publisher FROM books WHERE publisher IS NULL AND published_year > 2020;

SELECT id, title FROM books ORDER BY id;
-- Output:
-- +----+----------------------+
-- | id | title                |
-- +----+----------------------+
-- |  1 | Half of a Yellow Sun |
-- |  2 | Americanah           |
-- |  3 | Dear Ijeawele        |
-- |  4 | Notes on Grief       |
-- |  5 | Norwegian Wood       |
-- |  6 | Kafka on the Shore   |
-- |  7 | Killing Commendatore |
-- |  9 | The Handmaid's Tale  |
-- | 10 | The Testaments       |
-- | 12 | Things Fall Apart    |
-- | 13 | Beloved              |
-- +----+----------------------+


SELECT id, name FROM authors WHERE id = 1;
-- Output:
-- +----+--------------------------+
-- | id | name                     |
-- +----+--------------------------+
-- |  1 | Chimamanda Ngozi Adichie |
-- +----+--------------------------+

SELECT id, title, author_id FROM books WHERE author_id = 1;
-- Output:
-- +----+----------------------+-----------+
-- | id | title                | author_id |
-- +----+----------------------+-----------+
-- |  1 | Half of a Yellow Sun |         1 |
-- |  2 | Americanah           |         1 |
-- |  3 | Dear Ijeawele        |         1 |
-- |  4 | Notes on Grief       |         1 |
-- +----+----------------------+-----------+

DELETE FROM authors WHERE id = 1;
-- Output:
-- ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails (`library_practice`.`books`, CONSTRAINT `books_ibfk_1` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)

SELECT id, name FROM authors WHERE id = 1;
-- Output:
-- +----+--------------------------+
-- | id | name                     |
-- +----+--------------------------+
-- |  1 | Chimamanda Ngozi Adichie |
-- +----+--------------------------+

SELECT id, title, author_id FROM books WHERE author_id = 1;
-- Output:
-- +----+----------------------+-----------+
-- | id | title                | author_id |
-- +----+----------------------+-----------+
-- |  1 | Half of a Yellow Sun |         1 |
-- |  2 | Americanah           |         1 |
-- |  3 | Dear Ijeawele        |         1 |
-- |  4 | Notes on Grief       |         1 |
-- +----+----------------------+-----------+
