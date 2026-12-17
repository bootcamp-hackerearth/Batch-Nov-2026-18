CREATE TABLE IF NOT EXISTS technician (
    tech_id VARCHAR(64) PRIMARY KEY,
    skills JSON NOT NULL,
    zone VARCHAR(64) NOT NULL,
    shift CHAR(1) NOT NULL,
    on_call BOOLEAN NOT NULL DEFAULT FALSE,
    CHECK (shift IN ('A', 'B', 'C'))
);

SELECT * FROM technician;
