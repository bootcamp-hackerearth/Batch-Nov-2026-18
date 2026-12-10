# Day 19 — SQL DDL (`CREATE TABLE`, Constraints, Foreign Keys, Indexes)

Pure MySQL 8.4 DDL scripts covering `library_practice` and `gym_practice`:
- [assignment1_create.sql](assignment1_create.sql): `authors` and `books` tables, column type rationales, `DECIMAL(4,2)` Stretch
- [assignment2_constraints.sql](assignment2_constraints.sql): `NOT NULL`, `UNIQUE`, `DEFAULT`, `CHECK` + cross-column Stretch check
- [assignment3_foreignkeys.sql](assignment3_foreignkeys.sql): `fk_books_author` (`ON DELETE RESTRICT`) + self-referencing `mentors` Stretch
- [assignment4_schema_design.sql](assignment4_schema_design.sql): `ALTER TABLE` evolution, indexes, `gym_practice` schema + composite `UNIQUE` Stretch

## Run in MySQL 8.4 CLI

```powershell
mysql -u root -p < day19/assignment1_create.sql
mysql -u root -p < day19/assignment2_constraints.sql
mysql -u root -p < day19/assignment3_foreignkeys.sql
mysql -u root -p < day19/assignment4_schema_design.sql
```
