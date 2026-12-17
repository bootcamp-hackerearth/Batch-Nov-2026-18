-- Requires parent table: work_order
CREATE TABLE IF NOT EXISTS part_issue (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    wo_id CHAR(36) NOT NULL,
    part_no VARCHAR(64) NOT NULL,
    qty INT NOT NULL,
    unit_cost DECIMAL(12, 2) NOT NULL,
    FOREIGN KEY (wo_id) REFERENCES work_order(wo_id),
    CHECK (qty >= 1)
);

SELECT * FROM part_issue;
