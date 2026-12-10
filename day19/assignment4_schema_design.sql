-- Assignment 4: ALTER TABLE, Indexes, and Schema Design (MySQL 8.4)
USE library_practice;

-- Task 1: Evolve live books schema without losing rows
ALTER TABLE books ADD COLUMN publisher VARCHAR(100) NULL;
DESCRIBE books;

ALTER TABLE books MODIFY COLUMN status VARCHAR(30) NOT NULL DEFAULT 'unrated';
DESCRIBE books;

ALTER TABLE books DROP COLUMN publisher;
DESCRIBE books;
SELECT id, title, status FROM books;  -- Existing rows remain intact after ALTER operations.

CREATE INDEX idx_books_author_id ON books(author_id);        -- Speeds up FK joins and author lookups.
CREATE INDEX idx_books_published_year ON books(published_year); -- Speeds up frequent year filters/ranges.

-- Task 2: Gym management schema (3+ tables, FKs, indexes, Stretch composite UNIQUE)
CREATE DATABASE IF NOT EXISTS gym_practice;
USE gym_practice;

CREATE TABLE IF NOT EXISTS members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS trainers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    specialty VARCHAR(80) NOT NULL
);

CREATE TABLE IF NOT EXISTS class_bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    trainer_id INT NOT NULL,
    class_name VARCHAR(100) NOT NULL,
    scheduled_at DATETIME NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'booked' CHECK (status IN ('booked', 'completed', 'cancelled')),
    FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE,
    FOREIGN KEY (trainer_id) REFERENCES trainers(id) ON DELETE RESTRICT,
    CONSTRAINT uq_member_trainer_slot UNIQUE (member_id, trainer_id, scheduled_at) -- Stretch
);

CREATE INDEX idx_bookings_scheduled_at ON class_bookings(scheduled_at);

-- Stretch verification (duplicate pair fails while repeating one column alone succeeds):
-- INSERT INTO members (full_name, email) VALUES ('Anna', 'anna@ex.com');
-- INSERT INTO trainers (full_name, specialty) VALUES ('Sam', 'Strength'), ('Lee', 'Yoga');
-- INSERT INTO class_bookings (member_id, trainer_id, class_name, scheduled_at) VALUES (1, 1, 'HIIT', '2026-12-15 09:00:00');
-- INSERT INTO class_bookings (member_id, trainer_id, class_name, scheduled_at) VALUES (1, 2, 'Yoga', '2026-12-15 10:00:00'); -- OK
-- INSERT INTO class_bookings (member_id, trainer_id, class_name, scheduled_at) VALUES (1, 1, 'HIIT', '2026-12-15 09:00:00');
-- -> ERROR 1062 (23000): Duplicate entry '1-1-2026-12-15 09:00:00' for key 'class_bookings.uq_member_trainer_slot'

/*
Design Note:
I used surrogate INT AUTO_INCREMENT primary keys on all three tables so member/trainer emails or names can change
without cascading primary-key updates. The riskiest ON DELETE decision was trainers -> class_bookings: using
ON DELETE RESTRICT protects upcoming bookings from disappearing silently if a trainer account is removed, whereas
member deletion cascades cleanly to remove a former member's bookings.
*/

-- Reflection (Gym vs Trainee schema):
-- Like Section 6's batches->trainees->submissions design, the hardest decision was trainer->class_bookings ON DELETE;
-- asking 'should a trainer's past/scheduled bookings vanish if a trainer leaves?' made RESTRICT the safer real-world rule.
