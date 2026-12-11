-- S2-T03 (W4D1): MySQL 8.4 DDL for asset and breakdown_request (TDD Section 13)
CREATE DATABASE IF NOT EXISTS maintenance_db;
USE maintenance_db;

CREATE TABLE IF NOT EXISTS asset (
    asset_id VARCHAR(64) PRIMARY KEY,
    zone VARCHAR(64) NOT NULL,
    criticality CHAR(1) NOT NULL CHECK (criticality IN ('A', 'B', 'C')),
    asset_class VARCHAR(64) NOT NULL DEFAULT 'general',
    energy_types JSON NOT NULL,
    cause_codes JSON NOT NULL
);

CREATE TABLE IF NOT EXISTS breakdown_request (
    request_id CHAR(36) PRIMARY KEY,
    asset_id VARCHAR(64) NOT NULL,
    reported_by VARCHAR(120) NOT NULL,
    symptom VARCHAR(500) NOT NULL CHECK (CHAR_LENGTH(TRIM(symptom)) BETWEEN 1 AND 500),
    safety_impact VARCHAR(16) NOT NULL CHECK (safety_impact IN ('none', 'minor', 'major')),
    production_impact VARCHAR(16) NOT NULL CHECK (production_impact IN ('none', 'partial', 'line_down')),
    priority VARCHAR(4) NOT NULL CHECK (priority IN ('P1', 'P2', 'P3', 'P4')),
    created_at DATETIME(6) NOT NULL,
    CONSTRAINT fk_breakdown_asset FOREIGN KEY (asset_id) REFERENCES asset(asset_id) ON DELETE RESTRICT
);

CREATE INDEX idx_breakdown_asset_id ON breakdown_request(asset_id);
