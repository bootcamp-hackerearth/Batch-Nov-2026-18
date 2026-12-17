-- Requires parent table: work_order
CREATE TABLE IF NOT EXISTS repair_record (
    wo_id CHAR(36) PRIMARY KEY,
    cause_code VARCHAR(64) NOT NULL,
    action_taken TEXT NOT NULL,
    downtime_min INT NOT NULL,
    root_cause_text TEXT,
    closed_by VARCHAR(128) NOT NULL,
    FOREIGN KEY (wo_id) REFERENCES work_order(wo_id),
    CHECK (downtime_min >= 0)
);

SELECT * FROM repair_record;
