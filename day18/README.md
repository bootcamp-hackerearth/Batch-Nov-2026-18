# Day 18 — Request Handling, Validation, Serialisation & CRUD API

Extends the Day 17 Flask App Factory + Blueprints with:
- `Trainee` dataclass (`to_dict()` / `from_dict()`)
- Consistent JSON envelope (`success()` / `failure()`)
- Payload validation (`validate_trainee_payload()`)
- Full CRUD (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`, plus `409 Conflict`)
- Filter -> sort -> paginate on `GET /api/v1/trainees`

## Run & Verify

```powershell
cd day18
..\.venv\Scripts\flask.exe --app run run --debug
..\.venv\Scripts\mypy.exe api/ config.py run.py tests/
..\.venv\Scripts\pytest.exe -v
```
