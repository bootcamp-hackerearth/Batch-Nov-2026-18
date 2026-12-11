# Day 20 — SQL DML (`INSERT`, `SELECT`, `WHERE`, `ORDER BY`, `UPDATE`, `DELETE`)

Pure MySQL 8.4 DML scripts built on top of Day 19's `library_practice` schema:
- [assignment1_insert_select.sql](assignment1_insert_select.sql): clean schema reset, 3 individual authors + 5-row multi-row book insert, 3 `SELECT` queries, `books_shortlist` via `INSERT...SELECT`
- [assignment2_where.sql](assignment2_where.sql): 6 `WHERE` filters, `= NULL` vs `IS NULL` trap, combined Stretch filter
- [assignment3_pagination.sql](assignment3_pagination.sql): `ORDER BY` tiebreakers, pages 1–3 with `LIMIT`/`OFFSET`, combined filter+sort+page
- [assignment4_update_delete.sql](assignment4_update_delete.sql): `SELECT`-before-`UPDATE`/`DELETE`, safe copy-table no-`WHERE` demo, `RESTRICT` FK test, Stretch `CASE` update

## Run in PowerShell

```powershell
Get-Content day20/assignment1_insert_select.sql | mysql -u root -p -t
Get-Content day20/assignment2_where.sql | mysql -u root -p -t
Get-Content day20/assignment3_pagination.sql | mysql -u root -p -t
Get-Content day20/assignment4_update_delete.sql | mysql -u root -p -t
```
