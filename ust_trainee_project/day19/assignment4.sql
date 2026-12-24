-- ALTER TABLE, Indexes and Schema Design
DROP DATABASE IF EXISTS library_practice;
CREATE DATABASE library_practice;

USE library_practice;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    country VARCHAR(60)
);
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'unrated',
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);
INSERT INTO authors (name, country) VALUES ('George Orwell', 'United Kingdom'), ('Chinua Achebe', 'Nigeria');
INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('1984',              1949, '9780451524935', 1),
    ('Animal Farm',       1945, '9780451526342', 1),
    ('Things Fall Apart', 1958, '9780385474542', 2);

SELECT COUNT(*) AS books_rows FROM books;
-- Output:
-- +------------+
-- | books_rows |
-- +------------+
-- |          3 |
-- +------------+

-- ADD a column. Existing rows get NULL in it.
ALTER TABLE books ADD COLUMN publisher VARCHAR(100);

DESCRIBE books;
-- Output:
-- +----------------+--------------+------+-----+---------+----------------+
-- | Field          | Type         | Null | Key | Default | Extra          |
-- +----------------+--------------+------+-----+---------+----------------+
-- | id             | int          | NO   | PRI | NULL    | auto_increment |
-- | title          | varchar(200) | NO   |     | NULL    |                |
-- | published_year | int          | NO   |     | NULL    |                |
-- | isbn           | varchar(20)  | NO   | UNI | NULL    |                |
-- | author_id      | int          | NO   | MUL | NULL    |                |
-- | status         | varchar(20)  | YES  |     | unrated |                |
-- | publisher      | varchar(100) | YES  |     | NULL    |                |
-- +----------------+--------------+------+-----+---------+----------------+

SELECT COUNT(*) AS books_rows FROM books;
-- Output:
-- +------------+
-- | books_rows |
-- +------------+
-- |          3 |
-- +------------+

ALTER TABLE books ADD COLUMN practice_note VARCHAR(50);
ALTER TABLE books MODIFY COLUMN title VARCHAR(300) NOT NULL;

DESCRIBE books;
-- Output:
-- +----------------+--------------+------+-----+---------+----------------+
-- | Field          | Type         | Null | Key | Default | Extra          |
-- +----------------+--------------+------+-----+---------+----------------+
-- | id             | int          | NO   | PRI | NULL    | auto_increment |
-- | title          | varchar(300) | NO   |     | NULL    |                |
-- | published_year | int          | NO   |     | NULL    |                |
-- | isbn           | varchar(20)  | NO   | UNI | NULL    |                |
-- | author_id      | int          | NO   | MUL | NULL    |                |
-- | status         | varchar(20)  | YES  |     | unrated |                |
-- | publisher      | varchar(100) | YES  |     | NULL    |                |
-- | practice_note  | varchar(50)  | YES  |     | NULL    |                |
-- +----------------+--------------+------+-----+---------+----------------+

SELECT COUNT(*) AS books_rows FROM books;
-- Output:
-- +------------+
-- | books_rows |
-- +------------+
-- |          3 |
-- +------------+

-- DROP the practice column
ALTER TABLE books DROP COLUMN practice_note;

DESCRIBE books;
-- Output:
-- +----------------+--------------+------+-----+---------+----------------+
-- | Field          | Type         | Null | Key | Default | Extra          |
-- +----------------+--------------+------+-----+---------+----------------+
-- | id             | int          | NO   | PRI | NULL    | auto_increment |
-- | title          | varchar(300) | NO   |     | NULL    |                |
-- | published_year | int          | NO   |     | NULL    |                |
-- | isbn           | varchar(20)  | NO   | UNI | NULL    |                |
-- | author_id      | int          | NO   | MUL | NULL    |                |
-- | status         | varchar(20)  | YES  |     | unrated |                |
-- | publisher      | varchar(100) | YES  |     | NULL    |                |
-- +----------------+--------------+------+-----+---------+----------------+

SELECT COUNT(*) AS books_rows FROM books;
-- Output:
-- +------------+
-- | books_rows |
-- +------------+
-- |          3 |
-- +------------+

SELECT id, title, published_year, status, publisher FROM books;
-- Output:
-- +----+-------------------+----------------+---------+-----------+
-- | id | title             | published_year | status  | publisher |
-- +----+-------------------+----------------+---------+-----------+
-- |  1 | 1984              |           1949 | unrated | NULL      |
-- |  2 | Animal Farm       |           1945 | unrated | NULL      |
-- |  3 | Things Fall Apart |           1958 | unrated | NULL      |
-- +----+-------------------+----------------+---------+-----------+

-- Task 2 - two indexes
CREATE INDEX idx_books_author_id ON books(author_id);
CREATE INDEX idx_books_published_year ON books(published_year);

SELECT index_name, column_name
FROM information_schema.statistics
WHERE table_schema = 'library_practice' AND table_name = 'books'
ORDER BY index_name;
-- Output:
-- +--------------------------+----------------+
-- | INDEX_NAME               | COLUMN_NAME    |
-- +--------------------------+----------------+
-- | idx_books_author_id      | author_id      |
-- | idx_books_published_year | published_year |
-- | isbn                     | isbn           |
-- | PRIMARY                  | id             |
-- +--------------------------+----------------+






DROP DATABASE IF EXISTS gym_practice;
CREATE DATABASE gym_practice;

USE gym_practice;

CREATE TABLE members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    phone VARCHAR(20),
    joined_on DATE NOT NULL DEFAULT (CURRENT_DATE)
);

CREATE TABLE trainers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    speciality VARCHAR(100),
    hourly_rate DECIMAL(6,2) NOT NULL CHECK (hourly_rate >= 0)
);

CREATE TABLE bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    trainer_id INT NOT NULL,
    class_name VARCHAR(100) NOT NULL,
    class_datetime DATETIME NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'booked'
        CHECK (status IN ('booked', 'attended', 'cancelled')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (member_id)  REFERENCES members(id)  ON DELETE CASCADE,
    FOREIGN KEY (trainer_id) REFERENCES trainers(id) ON DELETE RESTRICT
);


CREATE INDEX idx_bookings_class_datetime ON bookings(class_datetime);

SHOW TABLES;
-- Output:
-- +------------------------+
-- | Tables_in_gym_practice |
-- +------------------------+
-- | bookings               |
-- | members                |
-- | trainers               |
-- +------------------------+

DESCRIBE bookings;
-- Output:
-- +----------------+--------------+------+-----+-------------------+-------------------+
-- | Field          | Type         | Null | Key | Default           | Extra             |
-- +----------------+--------------+------+-----+-------------------+-------------------+
-- | id             | int          | NO   | PRI | NULL              | auto_increment    |
-- | member_id      | int          | NO   | MUL | NULL              |                   |
-- | trainer_id     | int          | NO   | MUL | NULL              |                   |
-- | class_name     | varchar(100) | NO   |     | NULL              |                   |
-- | class_datetime | datetime     | NO   | MUL | NULL              |                   |
-- | status         | varchar(20)  | NO   |     | booked            |                   |
-- | created_at     | datetime     | YES  |     | CURRENT_TIMESTAMP | DEFAULT_GENERATED |
-- +----------------+--------------+------+-----+-------------------+-------------------+

SHOW CREATE TABLE bookings\G
-- Output:
-- *************************** 1. row ***************************
--        Table: bookings
-- Create Table: CREATE TABLE `bookings` (
--   `id` int NOT NULL AUTO_INCREMENT,
--   `member_id` int NOT NULL,
--   `trainer_id` int NOT NULL,
--   `class_name` varchar(100) NOT NULL,
--   `class_datetime` datetime NOT NULL,
--   `status` varchar(20) NOT NULL DEFAULT 'booked',
--   `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
--   PRIMARY KEY (`id`),
--   KEY `member_id` (`member_id`),
--   KEY `trainer_id` (`trainer_id`),
--   KEY `idx_bookings_class_datetime` (`class_datetime`),
--   CONSTRAINT `bookings_ibfk_1` FOREIGN KEY (`member_id`) REFERENCES `members` (`id`) ON DELETE CASCADE,
--   CONSTRAINT `bookings_ibfk_2` FOREIGN KEY (`trainer_id`) REFERENCES `trainers` (`id`) ON DELETE RESTRICT,
--   CONSTRAINT `bookings_chk_1` CHECK ((`status` in (_utf8mb4'booked',_utf8mb4'attended',_utf8mb4'cancelled')))
-- ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
