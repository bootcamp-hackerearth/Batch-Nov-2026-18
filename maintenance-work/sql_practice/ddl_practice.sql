
-- SPRINT 2 - DDL PRACTICE

-- 1. CREATE DATABASE
CREATE DATABASE IF NOT EXISTS maintenance_sql_practice;

USE maintenance_sql_practice;

-- 2. CREATE TABLE
CREATE TABLE practice_asset (
    asset_id INT PRIMARY KEY,
    asset_name VARCHAR(100) NOT NULL,
    zone VARCHAR(50),
    criticality CHAR(1)
);

-- 3. ALTER TABLE - ADD COLUMN
ALTER TABLE practice_asset
ADD COLUMN status VARCHAR(20) DEFAULT 'ACTIVE';

-- 4. CREATE ANOTHER TABLE WITH FOREIGN KEY
CREATE TABLE practice_work_order (
    wo_id INT PRIMARY KEY,
    asset_id INT,
    description VARCHAR(200),
    FOREIGN KEY (asset_id)
        REFERENCES practice_asset(asset_id)
);

-- 5. VIEW TABLE STRUCTURE
DESCRIBE practice_asset;

DESCRIBE practice_work_order;

-- 6. VIEW CREATED TABLES
SHOW TABLES;

-- 7. DROP A PRACTICE TABLE
CREATE TABLE temporary_table (
    id INT PRIMARY KEY
);

DROP TABLE temporary_table;
