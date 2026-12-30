
-- SPRINT 2 - AGGREGATE FUNCTIONS AND JOINS

USE maintenance_sql_practice;

-- Add repair hours column
ALTER TABLE practice_work_order
ADD COLUMN repair_hours DECIMAL(5,2);

-- Insert sample work orders
INSERT INTO practice_work_order
(wo_id, asset_id, description, repair_hours)
VALUES
(201, 101, 'Motor bearing repair', 2.50),
(202, 101, 'Motor alignment', 1.50),
(203, 102, 'Pump seal replacement', 4.00),
(204, 102, 'Pump inspection', 3.00);

-- INNER JOIN
SELECT
    a.asset_id,
    a.asset_name,
    w.wo_id,
    w.description
FROM practice_asset a
INNER JOIN practice_work_order w
ON a.asset_id = w.asset_id;

-- Aggregate functions with GROUP BY
SELECT
    a.asset_name,
    COUNT(w.wo_id) AS total_work_orders,
    SUM(w.repair_hours) AS total_repair_hours,
    AVG(w.repair_hours) AS average_repair_hours
FROM practice_asset a
INNER JOIN practice_work_order w
ON a.asset_id = w.asset_id
GROUP BY a.asset_id, a.asset_name;

-- HAVING
SELECT
    a.asset_name,
    COUNT(w.wo_id) AS total_work_orders
FROM practice_asset a
INNER JOIN practice_work_order w
ON a.asset_id = w.asset_id
GROUP BY a.asset_id, a.asset_name
HAVING COUNT(w.wo_id) >= 2;
