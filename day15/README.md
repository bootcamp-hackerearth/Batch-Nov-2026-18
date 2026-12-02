# Day 15 — Trainee Gradebook CLI

## Setup

```powershell
cd day15
..\.venv\Scripts\Activate.ps1
```

## Demo Commands

```powershell
python cli.py load trainees.txt
python cli.py list --passing
python cli.py add Eve 150
python cli.py report
python cli.py fetch 3
python cli.py save backup.json
python cli.py load-state backup.json
```

## Checks

```powershell
mypy gradebook/ cli.py
pytest -v --cov=gradebook --cov-report=term-missing
```
