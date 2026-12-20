# MFG-CP-06 – Sprint 2 API Documentation

## 1. Project Overview

MFG-CP-06 (Breakdown & Corrective Work Order Management) is a manufacturing maintenance management application.

It provides REST APIs to manage equipment breakdowns, calculate priorities, assign technicians, track work orders, manage spare parts, monitor SLA deadlines and generate maintenance reports.

Sprint 2 extends the maintenance application with a Flask REST API and MySQL database.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| Flask | REST API development |
| MySQL | Relational database |
| SQLAlchemy | Database ORM |
| Flask-Migrate | Database schema migrations |
| Postman | API testing |
| Pytest | Automated testing |
| MyPy | Static type checking |

## 3. Project Architecture

The backend is organized into modules based on their responsibilities.

### api/

Contains the Flask application and database integration.

| File | Responsibility |
|---|---|
| app.py | Creates and configures the Flask application. |
| database.py | Manages MySQL connections and database sessions. |
| models.py | Defines SQLAlchemy database models. |
| routes.py | Implements REST API endpoints. |
| run.py | Starts the Flask application. |
| seed_assets.py | Inserts sample asset records. |
| seed_technicians.py | Inserts sample technician records. |
| seed_spare_stock.py | Inserts sample spare stock records. |
| seed_breakdowns.py | Inserts 300 historical breakdown records. |
| seed_all.py | Runs all four seed scripts. |

### intake/

Handles breakdown request processing.

- request.py – Defines breakdown request data structures.
- priority.py – Calculates breakdown priority.

### workorders/

Handles corrective maintenance operations.

- dispatch.py – Selects suitable technicians.
- lifecycle.py – Manages work order status changes.
- lockout.py – Handles equipment lockout requirements.
- parts.py – Manages spare-part consumption.
- repair.py – Handles repair and closure operations.

### sla/

- monitor.py – Monitors SLA deadlines and notifications.

### reports/

- mttr.py – Calculates Mean Time To Repair.
- repeats.py – Identifies repeated equipment failures.

### migrations/

Contains database migration scripts managed by Flask-Migrate.

### tests/

Contains automated tests for API endpoints and business logic.

## 4. Database Design

The application uses MySQL to store maintenance information.

| Table | Purpose |
|---|---|
| asset | Stores equipment details. |
| technician | Stores technician information, skills and availability. |
| breakdown_request | Stores reported equipment breakdowns. |
| work_order | Stores corrective maintenance work orders. |
| repair_record | Stores repair and root-cause information. |
| part_issue | Stores spare parts issued for work orders. |
| spare_stock | Maintains available spare-part quantities. |

Flask-SQLAlchemy models use the beginner-friendly `db.Model` and `db.Column` style. Flask-Migrate manages changes to the database schema.

## 5. Application Workflow

1. A breakdown request is submitted through the API.
2. The system calculates its priority.
3. A work order is created.
4. A suitable technician is assigned.
5. The technician starts the work order.
6. Equipment lockout requirements are validated.
7. Spare parts are issued when required.
8. Repair information is recorded.
9. The work order is completed and closed.
10. Maintenance reports and SLA monitoring provide operational information.

## 6. API Endpoints

Base URL:

`http://127.0.0.1:5000/api/v1`

| Method | Endpoint | Description |
|---|---|---|
| POST | /breakdowns | Creates a breakdown request. |
| GET | /work-orders | Lists and filters work orders. |
| POST | /work-orders/{wo_id}/assign | Assigns a technician. |
| POST | /work-orders/{wo_id}/start | Starts a work order. |
| POST | /work-orders/{wo_id}/parts | Issues spare parts. |
| POST | /work-orders/{wo_id}/complete | Completes maintenance work. |
| POST | /work-orders/{wo_id}/close | Closes a work order. |
| GET | /reports/mttr | Generates an MTTR report. |
| GET | /reports/repeats | Identifies repeated equipment failures. |
| GET | /sla/notifications | Retrieves active SLA notifications. |

## 7. Configuration

The application uses environment variables for database credentials and sensitive settings.

The `.env` file is maintained in the project root directory.

The `.env.example` file provides sample configuration keys without exposing actual credentials.

Configuration includes:

- MySQL database credentials.
- Database name.
- Application secret key.
- P1, P2, P3 and P4 response targets.
- Repeat failure window.

Do not commit the actual `.env` file to Git.

## 8. Installation and Setup

### Step 1: Navigate to the application directory

```powershell
cd maintenance-work
```

### Step 2: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 3: Configure MySQL

Ensure MySQL Server is running.

Configure the database credentials in the `.env` file located in the project root.

### Step 4: Check migration history

```powershell
python -m flask --app api.app db history
```

### Step 5: Apply database migrations

```powershell
python -m flask --app api.app db upgrade
```

## 9. Running the Application

Start the Flask API:

```powershell
python -m api.run
```

Base URL:

`http://127.0.0.1:5000/api/v1`

Keep the terminal running while testing API requests.

## 10. Sample Data

The project seeds:

- 40 assets across 3 zones.
- 12 technicians.
- 10 spare stock items.
- 300 historical breakdown records.

The breakdown seeder uses random seed 42 to generate consistent sample data. Seed scripts skip records that already exist.

Run:

```powershell
python -m api.seed_all
```

## 11. Database Migrations

Flask-Migrate manages database schema changes.

The migration history contains:

| Migration | Description |
|---|---|
| Initial maintenance tables | Creates the core maintenance tables. |
| Spare stock migration | Creates the spare_stock table. |
| Asset class migration | Adds the asset class field. |

Current migration revision:

`b7c4a2d91e10`

Apply migrations:

```powershell
python -m flask --app api.app db upgrade
```

Check the current revision:

```powershell
python -m flask --app api.app db current
```

## 12. Testing

Run the automated test suite:

```powershell
python -m pytest -v
```

Run MyPy:

```powershell
python -m mypy .
```

The tests cover breakdown priority, technician dispatch, work order operations, lockout validation, parts consumption, repair closure, SLA monitoring and maintenance reports.

## 13. Postman API Testing

The project includes a Postman collection containing the nine Sprint 2 API endpoints.

Collection location:

`postman/collections/MFG-CP-06-Sprint2.postman_collection.json`

Import the collection into Postman.

Start the Flask application before sending API requests.

Use the collection to test the available endpoints.

## 14. Project Deliverables

Sprint 2 provides:

- Flask REST API.
- MySQL database integration.
- SQLAlchemy database models.
- Breakdown and work order management.
- Technician assignment.
- Lockout validation.
- Spare-part consumption.
- Repair closure.
- SLA monitoring and notifications.
- MTTR and repeat-failure reports.
- Historical breakdown sample data seeding.
- Database migration management.
- Automated tests.
- Postman API collection.

## 15. Sprint 2 Outcome

The completed Sprint 2 application provides a database-backed Flask REST API for managing manufacturing equipment breakdowns and corrective maintenance operations.

It establishes the backend foundation for the next stages of the MFG-CP-06 project.