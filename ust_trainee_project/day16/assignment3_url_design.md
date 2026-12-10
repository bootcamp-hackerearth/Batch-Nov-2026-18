# Day 16 - Assignment 3: Designing a RESTful URL Scheme

**Study Notes Reference:** Section 5 (REST Principles)  
**Domain:** Library Management System (`books`, `members`, `loans`)

---

## 1. RESTful URL Scheme Design

All endpoints follow REST conventions:
- **Resource-oriented nouns** (pluralized collection names, no verbs).
- **Version prefix** (`/api/v1/`) on every route.
- **Update Method Choice (`PATCH` vs. `PUT`):** `PATCH` is chosen for updating `books` and `members` because clients typically update single attributes (such as changing a book's availability status or a member's email address) without needing to resend the entire resource payload.

| Method | URL | Purpose | Status Code |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/books` | List all books in the library catalog | `200 OK` |
| `GET` | `/api/v1/books/<id>` | Retrieve a single book by its ID | `200 OK` |
| `POST` | `/api/v1/books` | Add a new book to the catalog | `201 Created` |
| `PATCH` | `/api/v1/books/<id>` | Partially update an existing book's details | `200 OK` |
| `DELETE` | `/api/v1/books/<id>` | Remove a book from the catalog | `204 No Content` |
| `GET` | `/api/v1/members` | List all registered library members | `200 OK` |
| `GET` | `/api/v1/members/<id>` | Retrieve a single member's profile by ID | `200 OK` |
| `POST` | `/api/v1/members` | Register a new library member | `201 Created` |
| `PATCH` | `/api/v1/members/<id>` | Partially update a member's contact/status fields | `200 OK` |
| `DELETE` | `/api/v1/members/<id>` | Delete a library member account | `204 No Content` |
| `GET` | `/api/v1/members/<id>/loans` | List all loans belonging to a specific member (nested resource) | `200 OK` |
| `POST` | `/api/v1/members/<id>/loans` | Create a new book loan for a specific member | `201 Created` |
| `GET` | `/api/v1/loans` | List all loans across the library | `200 OK` |
| `GET` | `/api/v1/loans/<id>` | Retrieve a specific loan record directly | `200 OK` |
| `PATCH` | `/api/v1/loans/<id>` | Update a loan (e.g., mark as returned or extend due date) | `200 OK` |

---

## 2. Rewriting Anti-Pattern (RPC-Style) URLs

| Bad URL | Rewritten RESTful URL | Rule Violated |
| :--- | :--- | :--- |
| `GET /getBooks` | `GET /api/v1/books` | Included the verb `get` in the URL path instead of letting the HTTP `GET` method express the action on the noun `/books`, and omitted the `/api/v1/` version prefix. |
| `POST /addNewBook` | `POST /api/v1/books` | Used the action phrase `addNewBook` in the URL rather than targeting the plural resource noun `/books` with `POST`, and lacked API versioning. |
| `POST /removeBook?id=4` | `DELETE /api/v1/books/4` | Used `POST` instead of the idempotent `DELETE` HTTP method, put the verb `remove` in the URL, and passed the resource identifier as a query parameter instead of a path segment. |
| `GET /book/4/getLoans` | `GET /api/v1/books/4/loans` | Used a singular resource name (`book` instead of `books`), embedded the verb `get` in the nested sub-resource (`getLoans`), and omitted the `/api/v1/` version prefix. |

---

## 3. Stretch: Pagination and Filtering

### Examples
- **Pagination on Books Collection:**  
  `GET /api/v1/books?page=2&per_page=20`
- **Filtering on Loans Collection:**  
  `GET /api/v1/loans?status=overdue`  
  `GET /api/v1/members/3/loans?status=active&page=1&per_page=10`

### Breaking vs. Non-Breaking Analysis
Adding optional query parameters (`?page=`, `?per_page=`, `?status=`) to an existing `v1` endpoint is a **non-breaking change**, provided that existing clients calling the endpoint *without* those query parameters still receive a valid default response structure without errors. Existing clients remain unaffected while newer clients can opt into pagination and filtering.

---

## Reflection

**Why provide a top-level `/api/v1/loans/<id>` route alongside `/api/v1/members/<id>/loans`?**  
A top-level `/api/v1/loans/<id>` route allows a client to look up, renew, or close (return) a specific loan directly when it only has the `loan_id` (for instance, scanning a loan receipt barcode at the return desk) without first querying which `member_id` owns that loan. A client prefers `/api/v1/members/<id>/loans` when viewing a specific member's borrowing history or issuing a new loan for that member, and prefers `/api/v1/loans/<id>` when operating directly on an individual loan record by its unique identifier.
