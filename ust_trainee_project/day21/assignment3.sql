-- Assignment 3: Self-Join

ALTER TABLE authors
    ADD COLUMN mentor_id INT NULL;

ALTER TABLE authors
    ADD CONSTRAINT fk_authors_mentor
    FOREIGN KEY (mentor_id) REFERENCES authors(id)
    ON DELETE SET NULL;


UPDATE authors
SET mentor_id = 1
WHERE id IN (2, 3);

SELECT
    mentee.name AS author_name,
    mentor.name AS mentor_name
FROM authors AS mentee
LEFT JOIN authors AS mentor
    ON mentee.mentor_id = mentor.id
ORDER BY mentee.id;


SELECT
    mentee.name AS author_name,
    mentor.name AS mentor_name
FROM authors AS mentee
LEFT JOIN authors AS mentor
    ON mentee.mentor_id = mentor.id
ORDER BY mentee.id;
