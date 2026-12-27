
USE library_practice;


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
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn CHAR(13) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);

INSERT INTO authors (name, country) VALUES
    ('Chimamanda Ngozi Adichie', 'Nigeria'),
    ('Haruki Murakami', 'Japan'),
    ('Brandon Sanderson', 'USA');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Half of a Yellow Sun',        2006, '9780007200283', 1),
    ('Americanah',                  2013, '9780307271082', 1),
    ('Norwegian Wood',              1987, '9780375704024', 2),
    ('Tress of the Emerald Sea',    2023, '9781250899668', 3),
    ('The Lost Metal',              2022, '9780765377085', 3),
    ('Yumi and the Nightmare Painter', 2023, '9781250322071', 3);

-- ===========================================================================
-- Task 1: sort by published_year DESC, then title ASC as a tiebreaker.
-- Two 2023 books (Tress..., Yumi...) must come out alphabetically.
-- ===========================================================================
SELECT id, title, published_year
FROM books
ORDER BY published_year DESC, title ASC;

-- Expected:
-- +----+--------------------------------+----------------+
-- | id | title                          | published_year |
-- +----+--------------------------------+----------------+
-- | 4  | Tress of the Emerald Sea       | 2023           |
-- | 6  | Yumi and the Nightmare Painter | 2023           |
-- | 5  | The Lost Metal                 | 2022           |
-- | 2  | Americanah                     | 2013           |
-- | 1  | Half of a Yellow Sun           | 2006           |
-- | 3  | Norwegian Wood                 | 1987           |
-- +----+--------------------------------+----------------+

-- ===========================================================================
-- Task 2: pages of per_page = 2, ordered by id.
--   page n  ->  LIMIT 2 OFFSET (n - 1) * 2
-- ===========================================================================
-- page 1: LIMIT 2 OFFSET 0  (rows 1..2)
SELECT id, title, published_year
FROM books
ORDER BY id
LIMIT 2 OFFSET 0;

-- Expected:
-- +----+----------------------+----------------+
-- | id | title                | published_year |
-- +----+----------------------+----------------+
-- | 1  | Half of a Yellow Sun | 2006           |
-- | 2  | Americanah           | 2013           |
-- +----+----------------------+----------------+

-- page 2: LIMIT 2 OFFSET 2  (rows 3..4)
SELECT id, title, published_year
FROM books
ORDER BY id
LIMIT 2 OFFSET 2;

-- Expected:
-- +----+--------------------------+----------------+
-- | id | title                    | published_year |
-- +----+--------------------------+----------------+
-- | 3  | Norwegian Wood           | 1987           |
-- | 4  | Tress of the Emerald Sea | 2023           |
-- +----+--------------------------+----------------+

-- page 3: LIMIT 2 OFFSET 4  (rows 5..6)
SELECT id, title, published_year
FROM books
ORDER BY id
LIMIT 2 OFFSET 4;

-- Expected:
-- +----+--------------------------------+----------------+
-- | id | title                          | published_year |
-- +----+--------------------------------+----------------+
-- | 5  | The Lost Metal                 | 2022           |
-- | 6  | Yumi and the Nightmare Painter | 2023           |
-- +----+--------------------------------+----------------+

-- ===========================================================================
-- Task 3: filter + sort + paginate in ONE query.
--   books published after 2015, year DESC, page 1 of per_page = 3.
--   page 1  ->  LIMIT 3 OFFSET 0
-- ===========================================================================
SELECT id, title, published_year
FROM books
WHERE published_year > 2015
ORDER BY published_year DESC, title ASC
LIMIT 3 OFFSET 0;

-- Expected:
-- +----+--------------------------------+----------------+
-- | id | title                          | published_year |
-- +----+--------------------------------+----------------+
-- | 4  | Tress of the Emerald Sea       | 2023           |
-- | 6  | Yumi and the Nightmare Painter | 2023           |
-- | 5  | The Lost Metal                 | 2022           |
-- +----+--------------------------------+----------------+
