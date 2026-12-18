# Maintenance Work Management System

## 1. Project Overview

The **Maintenance Work Management System** is a Breakdown and Corrective
Work Order Management System.

It helps maintenance teams manage equipment breakdowns and corrective
maintenance activities. Users can report breakdowns, assign technicians,
track repair work, record spare parts, and generate maintenance reports.

The system is designed to make breakdown handling more organized and to
maintain a record of maintenance activities.

## 2. Main Features

-   Report equipment breakdowns.
-   Assign priorities to breakdown requests.
-   Assign suitable technicians to work orders.
-   Track work-order status throughout the repair process.
-   Enforce lockout/tagout confirmation when required.
-   Record spare parts used during repairs.
-   Record repair actions and downtime.
-   Close completed work orders with repair details.
-   Generate Mean Time To Repair (MTTR) reports.
-   Identify repeat failures for assets.
-   Monitor response targets for high-priority breakdowns.

## 3. Technologies Used

-   Python
-   Flask
-   MySQL
-   SQLAlchemy
-   Flask-Migrate
-   Pytest
-   Postman

## 4. Project Structure

The application is organized into modules based on their
responsibilities.

``` text
maintenance-work/
│
├── api/
│   ├── __init__.py
│   └── routes.py
│
├── intake/
│   ├── __init__.py
│   ├── request.py
│   └── priority.py
│
├── models/
│   ├── __init__.py
│   ├── base.py
│   ├── asset.py
│   ├── breakdown_request.py
│   ├── work_order.py
│   ├── technician.py
│   ├── repair_record.py
│   └── part_issue.py
│
├── workorders/
│   ├── lifecycle.py
│   ├── dispatch.py
│   ├── lockout.py
│   ├── repair.py
│   └── parts.py
│
├── reports/
│   ├── mttr.py
│   └── repeats.py
│
├── sla/
│   └── monitor.py
│
├── scripts/
│   └── seed.py
│
├── tests/
│
├── migrations/
│
├── sql_practice/
│
├── app.py
├── database.py
└── README.md
```

### Folder Responsibilities

  -----------------------------------------------------------------------
  Folder/File                         Responsibility
  ----------------------------------- -----------------------------------
  `api/`                              Defines the Flask application and
                                      API routes.

  `intake/`                           Handles breakdown request intake
                                      and priority calculation.

  `models/`                           Contains SQLAlchemy database
                                      models.

  `workorders/`                       Handles technician dispatch,
                                      work-order lifecycle,
                                      lockout/tagout, repairs, and parts.

  `reports/`                          Generates MTTR and repeat-failure
                                      reports.

  `sla/`                              Checks response targets and
                                      identifies overdue work.

  `scripts/`                          Contains project support scripts,
                                      including the seed script.

  `tests/`                            Contains automated tests.

  `migrations/`                       Contains database migration files
                                      managed by Flask-Migrate.

  `sql_practice/`                     Contains SQL practice materials
                                      used in the project workspace.

  `app.py`                            Application entry point.

  `database.py`                       Database connection configuration.
  -----------------------------------------------------------------------

## 5. Database Setup

The project uses MySQL.

### Step 1: Open MySQL

Open MySQL Command Line Client or MySQL Workbench and connect to your
MySQL server.

### Step 2: Create the database

Run:

``` sql
CREATE DATABASE maintenance_work;
```

### Step 3: Configure the database connection

Configure the database connection using the environment settings
expected by `database.py`.

Make sure the configuration contains the correct:

-   MySQL host
-   MySQL port
-   Database name: `maintenance_work`
-   MySQL username
-   MySQL password

Do not commit real database passwords or other secrets to the Git
repository.

### Step 4: Apply database migrations

From the `maintenance-work` folder, apply the project's existing
migrations:

``` powershell
py -m flask --app app db upgrade
```

If the project is configured to create its tables through another
documented setup command, follow that project configuration instead.

## 6. Install Dependencies

Open PowerShell and move to the project folder:

``` powershell
cd maintenance-work
```

If the project contains a `requirements.txt` file, install its
dependencies using:

``` powershell
py -m pip install -r requirements.txt
```

If there is no `requirements.txt`, install the packages listed in the
project's dependency configuration. Keep the dependency list consistent
with the imports used by the application.

## 7. Run the Application

From the `maintenance-work` folder, run:

``` powershell
py app.py
```

The Flask application runs locally at:

``` text
http://127.0.0.1:5000
```

The API base URL is:

``` text
http://127.0.0.1:5000/api/v1
```

Keep the terminal running while testing the APIs.

## 8. API Endpoints

All API endpoints use the base URL:

``` text
http://127.0.0.1:5000/api/v1
```

  -----------------------------------------------------------------------------------------
                    No. Method           Endpoint                          Purpose
  --------------------- ---------------- --------------------------------- ----------------
                      1 POST             `/breakdowns`                     Submit a new
                                                                           equipment
                                                                           breakdown
                                                                           request.

                      2 GET              `/work-orders`                    Retrieve work
                                                                           orders, with
                                                                           optional status
                                                                           and priority
                                                                           filters.

                      3 POST             `/work-orders/{wo_id}/assign`     Assign a
                                                                           technician to a
                                                                           work order.

                      4 POST             `/work-orders/{wo_id}/start`      Start repair
                                                                           work after
                                                                           required
                                                                           lockout/tagout
                                                                           checks.

                      5 POST             `/work-orders/{wo_id}/parts`      Record spare
                                                                           parts issued for
                                                                           a work order.

                      6 POST             `/work-orders/{wo_id}/complete`   Record the
                                                                           repair action
                                                                           and mark the
                                                                           repair work
                                                                           complete.

                      7 POST             `/work-orders/{wo_id}/close`      Close a work
                                                                           order with
                                                                           repair details
                                                                           and downtime.

                      8 GET              `/reports/mttr`                   Retrieve the
                                                                           Mean Time To
                                                                           Repair report.

                      9 GET              `/reports/repeats`                Retrieve the
                                                                           repeat-failure
                                                                           report.
  -----------------------------------------------------------------------------------------

Replace `{wo_id}` with the actual work-order ID when sending a request.

### Optional Query Parameters

**List work orders**

``` text
GET /work-orders?status=new&priority=P1
```

The status and priority filters are optional.

**MTTR report**

``` text
GET /reports/mttr
```

The report supports the filters implemented by the API, such as asset
class and date range.

**Repeat-failure report**

``` text
GET /reports/repeats?days=30
```

The `days` parameter specifies the period used for the repeat-failure
report.

## 9. API Testing Using Postman

Postman can be used to test the REST API endpoints.

### Steps

1.  Start the Flask application.
2.  Open Postman.
3.  Create a request and select the required HTTP method.
4.  Enter the API URL.
5.  Add the required JSON request body for POST endpoints.
6.  Send the request.
7.  Check the HTTP status code and response body.

Use valid IDs and request data from the project database when testing
endpoints that depend on existing assets, technicians, or work orders.

## 10. Run Automated Tests

The project uses Pytest for automated testing.

Open PowerShell in the `maintenance-work` folder and run:

``` powershell
py -m pytest -v
```

To run a particular test file:

``` powershell
py -m pytest tests/test_acceptance.py -v
```

Review the test output and confirm that the tests pass.

## 11. Maintenance Workflow

The general maintenance workflow is:

1.  A user submits an equipment breakdown request.
2.  The system evaluates the request and assigns a priority.
3.  A work order is created.
4.  A suitable technician is assigned.
5.  The technician confirms the required lockout/tagout information and
    starts the work.
6.  Spare parts used during the repair are recorded.
7.  The repair action is recorded and the work is marked complete.
8.  The work order is closed with the required repair details and
    downtime.
9.  Maintenance reports can be generated from the recorded information.

## 12. Reports

### Mean Time To Repair (MTTR)

The MTTR report calculates the average downtime for closed work orders.

The calculation used is:

``` text
MTTR = Total downtime minutes / Number of closed work orders
```

### Repeat Failure Report

The repeat-failure report identifies assets that have experienced
repeated failures with the same cause code within the selected period.

## 13. Important Notes

-   Make sure the MySQL server is running before starting the
    application.
-   Make sure the database connection settings are correct.
-   Use the correct asset ID and work-order ID when testing APIs.
-   Follow the lockout/tagout requirements before starting repair work.
-   Do not store database passwords or other secrets in source control.
-   Run the automated tests after making code changes.
-   Push project changes to the Sprint 2 branch:

``` text
feature/POD18_Giritharan_Project_Sprint2
```

## 14. Project Goal

The goal of this project is to provide an organized way to manage
equipment breakdowns and corrective maintenance activities, from
reporting a breakdown through technician assignment, repair, work-order
closure, and maintenance reporting.
