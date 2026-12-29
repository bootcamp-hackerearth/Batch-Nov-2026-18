-- S2-T03, S2-T06, S2-T09 (W4D1-W4D3): MySQL 8.4 DDL for all 6 tables (TDD Section 13)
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
    CONSTRAINT fk_breakdown_asset FOREIGN KEY (asset_id) REFERENCES asset(asset_id) ON DELETE RESTRICT,
    INDEX idx_breakdown_asset_id (asset_id)
);

CREATE TABLE IF NOT EXISTS technician (
    tech_id VARCHAR(64) PRIMARY KEY,
    skills JSON NOT NULL,
    zone VARCHAR(64) NOT NULL,
    shift CHAR(1) NOT NULL CHECK (shift IN ('A', 'B', 'C')),
    on_call BOOLEAN NOT NULL DEFAULT FALSE,
    absent BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS work_order (
    wo_id CHAR(36) PRIMARY KEY,
    request_id CHAR(36) NOT NULL,
    asset_id VARCHAR(64) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'new'
        CHECK (status IN ('new', 'assigned', 'in_progress', 'waiting_parts', 'completed', 'closed')),
    priority VARCHAR(4) NOT NULL DEFAULT 'P4' CHECK (priority IN ('P1', 'P2', 'P3', 'P4')),
    skill_required VARCHAR(32) NOT NULL,
    technician_id VARCHAR(64) NULL,
    lock_out_confirmed BOOLEAN NOT NULL DEFAULT FALSE,
    lock_number VARCHAR(64) NULL,
    due_by DATETIME(6) NOT NULL,
    started_at DATETIME(6) NULL,
    completed_at DATETIME(6) NULL,
    closed_at DATETIME(6) NULL,
    action_taken TEXT NULL,
    CONSTRAINT fk_wo_request FOREIGN KEY (request_id) REFERENCES breakdown_request(request_id) ON DELETE RESTRICT,
    CONSTRAINT fk_wo_asset FOREIGN KEY (asset_id) REFERENCES asset(asset_id) ON DELETE RESTRICT,
    CONSTRAINT fk_wo_technician FOREIGN KEY (technician_id) REFERENCES technician(tech_id) ON DELETE SET NULL,
    INDEX idx_wo_status_priority (status, priority),
    INDEX idx_wo_asset_id (asset_id),
    INDEX idx_wo_technician_id (technician_id)
);

CREATE TABLE IF NOT EXISTS repair_record (
    wo_id CHAR(36) PRIMARY KEY,
    cause_code VARCHAR(64) NOT NULL,
    action_taken TEXT NOT NULL,
    downtime_min INT NOT NULL CHECK (downtime_min >= 0),
    root_cause_text TEXT NULL,
    closed_by VARCHAR(120) NOT NULL,
    CONSTRAINT fk_repair_wo FOREIGN KEY (wo_id) REFERENCES work_order(wo_id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS spare_stock (
    part_no VARCHAR(50) PRIMARY KEY,
    stock_qty INT NOT NULL CHECK (stock_qty >= 0),
    unit_cost DECIMAL(12,2) NOT NULL CHECK (unit_cost >= 0),
    UNIQUE KEY uq_spare_stock_part_cost (part_no, unit_cost)
);

CREATE TABLE IF NOT EXISTS part_issue (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    wo_id CHAR(36) NOT NULL,
    part_no VARCHAR(50) NOT NULL,
    qty INT NOT NULL CHECK (qty >= 1),
    unit_cost DECIMAL(12,2) NOT NULL CHECK (unit_cost >= 0),
    CONSTRAINT fk_part_wo FOREIGN KEY (wo_id) REFERENCES work_order(wo_id) ON DELETE RESTRICT,
    CONSTRAINT fk_part_stock FOREIGN KEY (part_no) REFERENCES spare_stock(part_no) ON DELETE RESTRICT,
    CONSTRAINT fk_part_stock_cost FOREIGN KEY (part_no, unit_cost) REFERENCES spare_stock(part_no, unit_cost) ON DELETE RESTRICT,
    INDEX idx_part_issue_wo_id (wo_id),
    INDEX idx_part_issue_part_no (part_no)
);
