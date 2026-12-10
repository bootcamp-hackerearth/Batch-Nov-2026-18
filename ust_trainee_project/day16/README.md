# UST ELEVATE Pre-Onboarding Python Full-Stack Program — Day 16

**Module:** HTTP & REST Fundamentals (Sprint 2, Week 4)  
**Environment:** Python 3.14.3  
**Repository Folder:** `ust_trainee_project/day16/`

---

## Overview

This project contains the completed Day 16 assignments covering HTTP request/response anatomy, HTTP methods and idempotency, status codes, headers and content negotiation, RESTful API design principles, and API versioning.

---

## Project Structure

```text
ust_trainee_project/
└── day16/
    ├── README.md
    ├── assignment1_anatomy.py
    ├── assignment2_methods_status.py
    ├── assignment3_url_design.md
    └── assignment4_versioning.md
```

---

## Setup & Execution

### Prerequisites
- Python 3.14.3 (or Python 3.10+)
- `requests` library

### Installation
```bash
pip install requests
```

### Running the Python Scripts
Navigate to the `day16` directory and run each script:

```bash
cd ust_trainee_project/day16
python assignment1_anatomy.py
python assignment2_methods_status.py
```

---

## Assignment Summaries

1. **`assignment1_anatomy.py`**: Inspects outgoing HTTP requests (`resp.request`) and incoming responses (`resp`) against JSONPlaceholder, compares `json=` vs. `data=` payload serialization and `Content-Type` headers, and demonstrates `Accept` header content negotiation.
2. **`assignment2_methods_status.py`**: Demonstrates idempotency live (`GET` vs. `POST`), deliberately triggers `200`, `201`, `404`, and `400`/`422` responses, implements `classify_status()`, and includes a retry safety policy function `would_retry()`.
3. **`assignment3_url_design.md`**: Designs a complete versioned RESTful URL scheme (`/api/v1/...`) for a Library Management System (`books`, `members`, `loans`), rewrites anti-pattern RPC-style URLs, and specifies pagination/filtering rules.
4. **`assignment4_versioning.md`**: Classifies API schema and endpoint modifications into breaking vs. non-breaking changes, defines `/api/v2/` migration routes with deprecation timelines (`Deprecation` and `Sunset` headers), and justifies day-one versioning.

---

## Git Workflow (Conventional Commits)

```bash
git checkout -b day16
git add day16/
git commit -m "feat(day16): complete HTTP anatomy, methods, REST design, and versioning assignments"
```
