# Day 22 — SQL Transactions (TCL) and Subqueries

Pure MySQL 8.4 scripts extending `library_practice` from Days 19–21:
- [assignment1_transactions.sql](assignment1_transactions.sql): atomic author+book `START TRANSACTION` / `COMMIT`, verified `UPDATE` undone with `ROLLBACK`, Stretch 3-insert failure rollback
- [assignment2_savepoint.sql](assignment2_savepoint.sql): 3-book batch insert with `SAVEPOINT` + `ROLLBACK TO SAVEPOINT`, corrected retry + `COMMIT`, Stretch 2-level savepoint rollback
- [assignment3_subqueries.sql](assignment3_subqueries.sql): scalar subquery, `IN` table subquery, `SELECT`-list subquery, aliased derived table, Stretch `INNER JOIN` rewrite, `ERROR 1248` note
- [assignment4_correlated.sql](assignment4_correlated.sql): correlated per-author average subquery, derived-table `JOIN` equivalent, second correlated `MAX` query, Stretch `EXPLAIN` plan comparison

## Run in MySQL 8.4 (in order `1 -> 4`)

```powershell
Get-Content day22/assignment1_transactions.sql | mysql -u root -p -t
Get-Content day22/assignment2_savepoint.sql | mysql -u root -p -t
Get-Content day22/assignment3_subqueries.sql | mysql -u root -p -t
Get-Content day22/assignment4_correlated.sql | mysql -u root -p -t
```
