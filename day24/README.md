# Day 24 — Wiring Flask to MySQL: Error Handling, CORS & Testing

Milestone 5: ORM-wired Trainee & Batch REST API with global JSON error handlers, custom exception mapping, explicit CORS origins, and full `pytest` + coverage suite against `TestConfig`.

## Run & Verify

```powershell
pip install -r day24/requirements.txt
pytest -v day24/tests/test_trainees.py --cov=day24/api --cov-report=term-missing
mypy day24/api day24/config.py day24/extensions.py day24/run.py
```
