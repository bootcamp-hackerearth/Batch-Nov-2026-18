-- Requires parent tables: breakdown_request, asset, technician
CREATE TABLE IF NOT EXISTS work_order (
    wo_id CHAR(36) PRIMARY KEY,
    request_id CHAR(36) NOT NULL,
    asset_id VARCHAR(64) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'new',
    skill_required VARCHAR(32) NOT NULL,
    technician_id VARCHAR(64),
    lock_out_confirmed BOOLEAN NOT NULL DEFAULT FALSE,
    lock_number VARCHAR(64),
    action_taken TEXT,
    due_by DATETIME NOT NULL,
    started_at DATETIME,
    completed_at DATETIME,
    closed_at DATETIME,
    FOREIGN KEY (request_id) REFERENCES breakdown_request(request_id),
    FOREIGN KEY (asset_id) REFERENCES asset(asset_id),
    FOREIGN KEY (technician_id) REFERENCES technician(tech_id),
    CHECK (status IN ('new', 'assigned', 'in_progress', 'waiting_parts', 'completed', 'closed'))
);

SELECT * FROM work_order;
