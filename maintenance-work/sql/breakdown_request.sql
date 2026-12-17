-- Requires parent table: asset
CREATE TABLE IF NOT EXISTS breakdown_request (
    request_id CHAR(36) PRIMARY KEY,
    asset_id VARCHAR(64) NOT NULL,
    reported_by VARCHAR(128) NOT NULL,
    symptom VARCHAR(500) NOT NULL,
    safety_impact VARCHAR(16) NOT NULL,
    production_impact VARCHAR(16) NOT NULL,
    priority VARCHAR(2) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (asset_id) REFERENCES asset(asset_id),
    CHECK (safety_impact IN ('none', 'minor', 'major')),
    CHECK (production_impact IN ('none', 'partial', 'line_down')),
    CHECK (priority IN ('P1', 'P2', 'P3', 'P4'))
);

SELECT * FROM breakdown_request;
