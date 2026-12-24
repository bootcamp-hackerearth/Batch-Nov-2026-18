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

SELECT id, title, published_year FROM books WHERE published_year > 2015;
-- Output:
-- +----+----------------------------------+----------------+
-- | id | title                            | published_year |
-- +----+----------------------------------+----------------+
-- |  3 | Dear Ijeawele                    |           2017 |
-- |  4 | Notes on Grief                   |           2021 |
-- |  7 | Killing Commendatore             |           2017 |
-- |  8 | The City and Its Uncertain Walls |           2023 |
-- | 10 | The Testaments                   |           2019 |
-- | 11 | Burning Questions                |           2022 |
-- +----+----------------------------------+----------------+

SELECT id, title, published_year FROM books WHERE published_year BETWEEN 2000 AND 2010;
-- Output:
-- +----+----------------------+----------------+
-- | id | title                | published_year |
-- +----+----------------------+----------------+
-- |  1 | Half of a Yellow Sun |           2006 |
-- |  6 | Kafka on the Shore   |           2002 |
-- +----+----------------------+----------------+

SELECT id, title, author_id FROM books WHERE author_id IN (1, 3, 5);
-- Output:
-- +----+----------------------+-----------+
-- | id | title                | author_id |
-- +----+----------------------+-----------+
-- |  1 | Half of a Yellow Sun |         1 |
-- |  2 | Americanah           |         1 |
-- |  3 | Dear Ijeawele        |         1 |
-- |  4 | Notes on Grief       |         1 |
-- |  9 | The Handmaid's Tale  |         3 |
-- | 10 | The Testaments       |         3 |
-- | 11 | Burning Questions    |         3 |
-- | 13 | Beloved              |         5 |
-- +----+----------------------+-----------+

SELECT id, title FROM books WHERE title LIKE 'N%';
-- Output:
-- +----+----------------+
-- | id | title          |
-- +----+----------------+
-- |  4 | Notes on Grief |
-- |  5 | Norwegian Wood |
-- +----+----------------+

SELECT id, title, publisher FROM books WHERE publisher = NULL;

SELECT COUNT(*) AS rows_found FROM books WHERE publisher = NULL;
-- Output:
-- +------------+
-- | rows_found |
-- +------------+
-- |          0 |
-- +------------+

SELECT id, title, publisher FROM books WHERE publisher IS NULL;
-- Output:
-- +----+----------------------------------+-----------+
-- | id | title                            | publisher |
-- +----+----------------------------------+-----------+
-- |  5 | Norwegian Wood                   | NULL      |
-- |  8 | The City and Its Uncertain Walls | NULL      |
-- | 11 | Burning Questions                | NULL      |
-- +----+----------------------------------+-----------+

SELECT id, title, published_year
FROM books
WHERE author_id = 1 AND (published_year > 2015 OR title LIKE 'A%');
-- Output:
-- +----+----------------+----------------+
-- | id | title          | published_year |
-- +----+----------------+----------------+
-- |  2 | Americanah     |           2013 |
-- |  3 | Dear Ijeawele  |           2017 |
-- |  4 | Notes on Grief |           2021 |
-- +----+----------------+----------------+
