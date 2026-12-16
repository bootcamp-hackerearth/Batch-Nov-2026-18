# Sprint 2 Guided Hands-on Tasks (`S2-T02` to `S2-T20`)

User-story guided labs from `MFG-CP-06_UserStory.xlsx` alongside `day16/`–`day22/`:

| User Story | Day | Folder / File | Summary |
| :--- | :--- | :--- | :--- |
| **S2-T02** | `W4D1` | [students_api/](students_api) | Flask `/hello`, JSON `GET`/`POST`, status codes, Postman collection |
| **S2-T05** | `W4D2` | [students_api/app/](students_api/app) | App factory `create_app()`, `/api/students` Blueprint, `config.py` env classes |
| **S2-T08** | `W4D3` | [students_api/app/routes/students.py](students_api/app/routes/students.py) | Full CRUD, validation + JSON error handlers, CORS for `http://localhost:5001` |
| **S2-T11** | `W4D4` | [library_db/schema.sql](library_db/schema.sql) | `library_db` (`authors`, `books`, `members`, `loans`), keys, `UNIQUE`/`CHECK` |
| **S2-T14** | `W4D5` | [library_db/queries.sql](library_db/queries.sql) | Seed data, 10 `SELECT` queries, loan transaction + `ROLLBACK` check |
| **S2-T17** | `W5D1` | [library_db/aggregates.sql](library_db/aggregates.sql) | 10 queries: counts, `GROUP BY`, `HAVING`, `CASE` loan statuses |
| **S2-T20** | `W5D2` | [library_db/joins.sql](library_db/joins.sql) | `INNER JOIN`, `LEFT JOIN ... IS NULL`, self-join, 4-table report |
| **S2-T23** | `W5D3` | [library_db/subqueries.sql](library_db/subqueries.sql) | Scalar subquery, `EXISTS`, correlated latest loan, two `WITH` CTE reports |
| **S2-T26** | `W5D4` | [library_api/](library_api) | Flask + SQLAlchemy `Author`, `Book`, `Member` ORM models, 1-to-many & CRUD |
| **S2-T29** | `W5D5` | [library_api/migrations/](library_api/migrations) | `Flask-Migrate` (init/migrate/upgrade + `isbn` column), `.env.example`, README & Postman |

## Run & Verify

```powershell
# Flask API (S2-T02, S2-T05, S2-T08)
pytest -v handson_sprint2/students_api/tests/test_students_api.py
mypy handson_sprint2/students_api/app handson_sprint2/students_api/config.py handson_sprint2/students_api/run.py

# MySQL 8.4 scripts (S2-T11 to S2-T20)
Get-Content handson_sprint2/library_db/schema.sql | mysql -u root -p
Get-Content handson_sprint2/library_db/queries.sql | mysql -u root -p -t
Get-Content handson_sprint2/library_db/aggregates.sql | mysql -u root -p -t
Get-Content handson_sprint2/library_db/joins.sql | mysql -u root -p -t
Get-Content handson_sprint2/library_db/subqueries.sql | mysql -u root -p -t
```

