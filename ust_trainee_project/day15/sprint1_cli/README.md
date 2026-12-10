# CLI Gradebook Application

Command-line trainee gradebook built for the UST ELEVATE Pre-Onboarding Program (Day 15 – Sprint 1 Capstone). It loads and validates trainee records, computes grades and summary statistics, persists state as JSON, and fetches supplementary records from a public REST API.

## Setup

From `day15/sprint1_cli`:

```bash
python -m pip install -r requirements.txt
```

## Usage

```bash
python cli.py load trainees.txt        # Load records (name:score format; invalid lines logged & skipped)
python cli.py add "Frank" 85           # Add a trainee (validates score 0–100)
python cli.py list                     # List all records sorted by score descending
python cli.py list --passing           # List passing records only (score >= 60)
python cli.py report                   # Show count, mean, min, max, and grade distribution
python cli.py fetch 1                  # Fetch supplementary record from public API
python cli.py save backup.json         # Save current records to JSON
python cli.py load-state backup.json   # Restore records from JSON
```

## Grading Scale & Input Format

- **Grades:** `85–100` A | `70–84` B | `60–69` C | `0–59` F (Passing mark: `60`)
- **Input (`name:score`):** e.g., `Alice:92`, `Bob:55` (malformed lines raise `RecordFormatError` internally, are logged as warnings, and are skipped).

## Quality Checks

```bash
python -m pytest -v                                         # 35 passed (offline, mocked API)
python -m pytest --cov=gradebook --cov-report=term-missing   # 99% coverage
python -m mypy gradebook cli.py                              # Success: no issues found in 8 source files
```

## Project Layout

```text
sprint1_cli/
├── gradebook/    # models, errors, parsing, reports, storage, services
├── tests/        # pytest unit & mocked-service test suite
├── cli.py        # thin argparse CLI entry point
├── trainees.txt  # sample input records
└── requirements.txt
```