# MFG-CP-06 – Breakdown & Corrective Work Order Management

## 1. Project Overview

MFG-CP-06 is a manufacturing maintenance management application for recording equipment breakdowns and managing corrective work orders. The Sprint 2 implementation provides a Flask REST API backed by a MySQL database.

The application supports breakdown registration, priority calculation, technician assignment, work-order tracking, lock-out/tag-out (LOTO) validation, spare-part issuing, repair closure, SLA monitoring, MTTR reporting and repeat-failure reporting.

## 2. Sprint 2 Technology Stack

- Python 3
- Flask REST API
- Flask-SQLAlchemy and SQLAlchemy
- MySQL with PyMySQL
- Flask-Migrate / Alembic
- python-dotenv for environment configuration
- Postman for API testing
- Pytest and pytest-cov for tests and coverage
- MyPy for static type checking

## 3. Project Structure

```text
MFG-CP-06/
├── README.md
├── .env.example
├── .gitignore
├── docs/
│   ├── API_README.md
│   └── user_stories.md
├── maintenance-work/
│   ├── api/
│   │   ├── app.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── routes.py
│   │   ├── run.py
│   │   ├── seed_all.py
│   │   ├── seed_assets.py
│   │   ├── seed_spare_stock.py
│   │   └── seed_technicians.py
│   ├── intake/
│   ├── workorders/
│   ├── sla/
│   ├── reports/
│   ├── migrations/
│   ├── tests/
│   ├── config.py
│   └── requirements.txt
└── postman/
    └── collections/
        └── MFG-CP-06-Sprint2.postman_collection.json
```

## 4. Main Features

- Register breakdown requests and calculate priority and response deadlines.
- Assign qualified technicians based on skills, shift, zone and workload.
- Manage work-order status and lifecycle.
- Enforce LOTO confirmation for assets that require it.
- Issue spare parts while checking stock availability and recording costs.
- Record repair details and validate closure requirements.
- Monitor applicable SLA response targets.
- Generate MTTR and repeat-failure reports.

## 5. Priority and Response Targets

| Condition | Priority |
|---|---|
| Major safety impact or production line down | P1 |
| Minor safety impact or partial production impact | P2 |
| No safety/production impact and asset criticality A | P2 |
| No safety/production impact and other criticality | P3 |
| Remaining applicable cases | P4 |

| Priority | Response target |
|---|---|
| P1 | 30 minutes |
| P2 | 2 hours |
| P3 | 8 hours |
| P4 | 3 working days |

## 6. Setup and Installation

### Prerequisites

- Python 3.13 or a compatible Python 3 version
- MySQL Server
- Postman (for API testing)

### Step 1: Open the project directory

Run these commands from the extracted `MFG-CP-06` directory:

```powershell
cd maintenance-work
```

### Step 2: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 3: Configure environment variables

Copy the `.env.example` file from the project root (`MFG-CP-06`) to a new file named `.env` in that same root directory. Set your local MySQL username and password in `.env` and keep the file private.

Example configuration keys are provided in `.env.example`. Do not commit or share `.env`.

### Step 4: Create the MySQL database

Start MySQL Server and create the database if it does not already exist. The default database name is `maintenance_db`:

```sql
CREATE DATABASE maintenance_db;
```

If you use another database name, update `DB_NAME` in the root `.env` file.

### Step 5: Apply database migrations

Run from the `maintenance-work` directory:

```powershell
python -m flask --app api.app db upgrade
```

### Step 6: Insert sample data

```powershell
python -m api.seed_all
```

The seed scripts add sample assets, technicians and spare-stock records. They skip records that already exist.

## 7. Run the API

From `maintenance-work`, run:

```powershell
python -m api.run
```

The local API is available at:

```text
http://127.0.0.1:5000/api/v1
```

Keep the terminal open while using the API. Stop the server with `Ctrl+C`.

## 8. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/breakdowns` | Create a breakdown request |
| GET | `/api/v1/work-orders` | List and filter work orders |
| POST | `/api/v1/work-orders/{wo_id}/assign` | Assign a technician |
| POST | `/api/v1/work-orders/{wo_id}/start` | Start a work order |
| POST | `/api/v1/work-orders/{wo_id}/parts` | Issue spare parts |
| POST | `/api/v1/work-orders/{wo_id}/complete` | Complete maintenance work |
| POST | `/api/v1/work-orders/{wo_id}/close` | Close a work order |
| GET | `/api/v1/reports/mttr` | Generate an MTTR report |
| GET | `/api/v1/reports/repeats` | Generate a repeat-failure report |

See [`docs/API_README.md`](docs/API_README.md) for API details and the setup guide.

## 9. Postman Testing

Import this collection into Postman:

```text
postman/collections/MFG-CP-06-Sprint2.postman_collection.json
```

Start the Flask API before sending requests. The collection contains requests for the Sprint 2 API operations.

## 10. Run Automated Checks

Run from `maintenance-work`:

```powershell
python -m pytest -v
python -m mypy .
```

## 11. Database Migrations

Check the current migration revision:

```powershell
python -m flask --app api.app db current
```

Apply any pending migrations:

```powershell
python -m flask --app api.app db upgrade
```

## 12. Configuration and Security

The root `.env.example` provides sample environment-variable names and default response-target settings. Create a private `.env` for local credentials. The `.env` file is excluded from the project archive and should remain excluded from Git.

Never place database passwords, secret keys or other credentials in source files, README files, screenshots or shared archives.
