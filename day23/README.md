# Day 23 — SQLAlchemy ORM (`Flask-SQLAlchemy` & `Flask-Migrate`)

Implements Assignments 1–4 + Stretch tasks using SQLAlchemy 2.0 `select()` / `db.session.execute()`:
- [extensions.py](extensions.py) & [api/__init__.py](api/__init__.py): `SQLAlchemy()` + `Migrate()` wired into `create_app()`, loading `SQLALCHEMY_DATABASE_URI` from `.env` ([config.py](config.py))
- [api/models/author.py](api/models/author.py): `Author` model with Day 19 DDL line-by-line mapping + `to_dict()`
- [api/models/book.py](api/models/book.py): `Book` & `Review` models with `back_populates`, plus `compare_n_plus_one()` proving `1 + N` (`4`) vs `joinedload` (`1`) query count
- [session_demo.py](session_demo.py): `add/commit`, tracked update, atomic `Author + Book` pair, `rollback` proof, and `IntegrityError` recovery
- [queries.py](queries.py): 5 Day 20/21 SQL queries translated to `select()`, `db.session.get()`, and Stretch 4-clause pipeline
- [tests/test_day23.py](tests/test_day23.py): automated `pytest` verifying all 4 assignments

## Run & Verify

```powershell
cd day23
..\.venv\Scripts\pytest.exe -v
..\.venv\Scripts\mypy.exe extensions.py config.py session_demo.py queries.py api/
```
