
-- SPRINT 2 - SUBQUERIES

USE maintenance_sql_practice;

-- 1. Single-row subquery
-- Find assets having more than the average repair hours

SELECT asset_name
FROM practice_asset
WHERE asset_id IN (
    SELECT asset_id
    FROM practice_work_order
    GROUP BY asset_id
    HAVING AVG(repair_hours) > (
        SELECT AVG(repair_hours)
        FROM practice_work_order
    )
);

-- 2. Multi-row subquery
-- Find assets that have work orders

SELECT asset_name
FROM practice_asset
WHERE asset_id IN (
    SELECT asset_id
    FROM practice_work_order
);

-- 3. Correlated subquery
-- Find work orders having more repair hours
-- than the average for their own asset

SELECT
    w.wo_id,
    w.description,
    w.repair_hours,
    w.asset_id
FROM practice_work_order w
WHERE w.repair_hours > (
    SELECT AVG(w2.repair_hours)
    FROM practice_work_order w2
    WHERE w2.asset_id = w.asset_id
);
