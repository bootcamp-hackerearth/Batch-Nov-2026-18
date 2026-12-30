
-- SPRINT 2 - DML AND TCL PRACTICE

USE maintenance_sql_practice;

-- 1. INSERT
INSERT INTO practice_asset
(asset_id, asset_name, zone, criticality)
VALUES
(101, 'Motor', 'Zone-1', 'A'),
(102, 'Pump', 'Zone-2', 'B'),
(103, 'Compressor', 'Zone-3', 'C');

-- 2. SELECT
SELECT * FROM practice_asset;

-- 3. UPDATE
UPDATE practice_asset
SET zone = 'Zone-4'
WHERE asset_id = 101;

SELECT * FROM practice_asset;

-- 4. SAVEPOINT
START TRANSACTION;

UPDATE practice_asset
SET zone = 'Zone-5'
WHERE asset_id = 101;

SAVEPOINT before_second_update;

UPDATE practice_asset
SET zone = 'Zone-6'
WHERE asset_id = 102;

-- 5. ROLLBACK TO SAVEPOINT
ROLLBACK TO SAVEPOINT before_second_update;

SELECT * FROM practice_asset;

-- 6. COMMIT
COMMIT;

-- 7. DELETE
DELETE FROM practice_asset
WHERE asset_id = 103;

SELECT * FROM practice_asset;
