CREATE DATABASE IF NOT EXISTS mfg_cp06_db;
CREATE DATABASE IF NOT EXISTS mfg_cp06_test_db;

USE mfg_cp06_db;

CREATE TABLE IF NOT EXISTS asset (
    asset_id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    asset_class VARCHAR(50) NOT NULL,
    zone VARCHAR(50) NOT NULL,
    criticality ENUM('A', 'B', 'C') NOT NULL,
    energy_types JSON NOT NULL,
    cause_codes JSON NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS technician (
    tech_id VARCHAR(36) PRIMARY KEY,
    skills JSON NOT NULL,
    zone VARCHAR(50) NOT NULL,
    shift ENUM('A', 'B', 'C') NOT NULL,
    on_call BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS breakdown_request (
    request_id VARCHAR(36) PRIMARY KEY,
    asset_id VARCHAR(36) NOT NULL,
    reported_by VARCHAR(100) NOT NULL,
    symptom VARCHAR(500) NOT NULL,
    safety_impact ENUM('none', 'minor', 'major') NOT NULL,
    production_impact ENUM('none', 'partial', 'line_down') NOT NULL,
    priority ENUM('P1', 'P2', 'P3', 'P4') NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_bd_asset FOREIGN KEY (asset_id) REFERENCES asset(asset_id)
);

CREATE TABLE IF NOT EXISTS work_order (
    wo_id VARCHAR(36) PRIMARY KEY,
    request_id VARCHAR(36) NOT NULL,
    asset_id VARCHAR(36) NOT NULL,
    status ENUM('new', 'assigned', 'in_progress', 'waiting_parts', 'completed', 'closed') NOT NULL DEFAULT 'new',
    skill_required VARCHAR(50) NOT NULL,
    technician_id VARCHAR(36) NULL,
    lock_out_confirmed BOOLEAN NOT NULL DEFAULT FALSE,
    lock_number VARCHAR(50) NULL,
    due_by TIMESTAMP NOT NULL,
    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    closed_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_wo_request FOREIGN KEY (request_id) REFERENCES breakdown_request(request_id),
    CONSTRAINT fk_wo_asset FOREIGN KEY (asset_id) REFERENCES asset(asset_id),
    CONSTRAINT fk_wo_tech FOREIGN KEY (technician_id) REFERENCES technician(tech_id)
);

CREATE TABLE IF NOT EXISTS repair_record (
    wo_id VARCHAR(36) PRIMARY KEY,
    cause_code VARCHAR(50) NOT NULL,
    action_taken TEXT NOT NULL,
    downtime_min INT NOT NULL,
    root_cause_text TEXT NULL,
    closed_by VARCHAR(100) NOT NULL,
    CONSTRAINT fk_rr_wo FOREIGN KEY (wo_id) REFERENCES work_order(wo_id)
);

CREATE TABLE IF NOT EXISTS part_issue (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    wo_id VARCHAR(36) NOT NULL,
    part_no VARCHAR(50) NOT NULL,
    qty INT NOT NULL,
    unit_cost DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    issued_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pi_wo FOREIGN KEY (wo_id) REFERENCES work_order(wo_id)
);