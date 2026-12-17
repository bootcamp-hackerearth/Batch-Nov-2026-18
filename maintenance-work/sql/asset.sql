CREATE TABLE IF NOT EXISTS asset (
    asset_id VARCHAR(64) PRIMARY KEY,
    zone VARCHAR(64) NOT NULL,
    criticality CHAR(1) NOT NULL,
    energy_types JSON NOT NULL,
    cause_codes JSON NOT NULL,
    CHECK (criticality IN ('A', 'B', 'C'))
);

SELECT * FROM asset;
