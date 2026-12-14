# Day 21 — SQL JOINs and Aggregation

Pure MySQL 8.4 scripts extending `library_practice` from Day 19/20:
- [assignment1_innerjoin.sql](assignment1_innerjoin.sql): 2-table & 3-table `INNER JOIN`, `reviews` table, row-count comparison, Stretch `EXISTS` check
- [assignment2_leftjoin.sql](assignment2_leftjoin.sql): `LEFT JOIN`, `IS NULL` unreviewed filter, `RIGHT JOIN` vs swapped `LEFT JOIN`, 3-table Stretch chain
- [assignment3_selfjoin.sql](assignment3_selfjoin.sql): self-referencing `mentor_id` FK on `authors`, `author`/`mentor` self-join, `ERROR 1066` note, 2-level Stretch self-join
- [assignment4_aggregation.sql](assignment4_aggregation.sql): `COUNT(*)` vs `COUNT(rating)`, `AVG`/`MIN`/`MAX`, `GROUP BY`, `ERROR 1111` `WHERE` vs `HAVING`, full pipeline, Stretch `HAVING AVG(r.rating) > 4`

## Run in MySQL 8.4 (in order `1 -> 4`)

```powershell
Get-Content day21/assignment1_innerjoin.sql | mysql -u root -p -t
Get-Content day21/assignment2_leftjoin.sql | mysql -u root -p -t
Get-Content day21/assignment3_selfjoin.sql | mysql -u root -p -t
Get-Content day21/assignment4_aggregation.sql | mysql -u root -p -t
```

