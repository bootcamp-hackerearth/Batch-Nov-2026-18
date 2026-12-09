# Assignment 3 — Designing a RESTful URL Scheme (Library System)

## 1. Resource URL Scheme (`/api/v1/`)

Resources: **`books`**, **`members`**, **`loans`** (nouns only, versioned under `/api/v1/`).

| Method | URL | Purpose | Status Code |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/books` | List all books (supports `?page=1&per_page=20`) | `200 OK` |
| `GET` | `/api/v1/books/<id>` | Get one book by ID | `200 OK` (`404` if missing) |
| `POST` | `/api/v1/books` | Create a new book | `201 Created` |
| `PATCH` | `/api/v1/books/<id>` | Partially update a book's fields (e.g. title or copies) | `200 OK` |
| `DELETE` | `/api/v1/books/<id>` | Remove a book | `204 No Content` |
| `GET` | `/api/v1/members` | List all members (supports `?page=1&per_page=20`) | `200 OK` |
| `GET` | `/api/v1/members/<id>` | Get one member by ID | `200 OK` (`404` if missing) |
| `POST` | `/api/v1/members` | Register a new member | `201 Created` |
| `PATCH` | `/api/v1/members/<id>` | Partially update member details (e.g. email or status) | `200 OK` |
| `DELETE` | `/api/v1/members/<id>` | Remove a member | `204 No Content` |
| `GET` | `/api/v1/members/<id>/loans` | List loans for a member (supports `?status=active` or `?status=overdue`) | `200 OK` |
| `POST` | `/api/v1/members/<id>/loans` | Create a loan for a member | `201 Created` |
| `GET` | `/api/v1/loans` | List all loans (supports `?status=overdue&page=1&per_page=20`) | `200 OK` |
| `GET` | `/api/v1/loans/<id>` | Get one loan by ID | `200 OK` |
| `PATCH` | `/api/v1/loans/<id>` | Update loan status (e.g. mark returned) | `200 OK` |

**Why `PATCH` instead of `PUT` for updates:**  
`PATCH` lets clients send only the fields they want to change (for example `{"available": false}` or `{"email": "new@mail.com"}`) instead of re-sending every field of the whole resource, which is safer and simpler for UI forms.

---

## 2. Fixing the Bad Verb-Oriented URLs

| Bad URL | Fixed RESTful URL | Rule Violated |
| :--- | :--- | :--- |
| `GET /getBooks` | `GET /api/v1/books` | Put a verb (`getBooks`) in the URL instead of a noun, and missed the `/api/v1/` version prefix. |
| `POST /addNewBook` | `POST /api/v1/books` | Put a verb (`addNewBook`) in the URL when `POST` already expresses creation, and lacked `/api/v1/`. |
| `POST /removeBook?id=4` | `DELETE /api/v1/books/4` | Used `POST` instead of `DELETE`, put a verb (`removeBook`) in the URL, and passed the resource ID as a query param instead of a path segment. |
| `GET /book/4/getLoans` | `GET /api/v1/books/4/loans` | Used a singular resource name with a verb (`getLoans`) instead of plural nouns (`/books/4/loans`) and missed `/api/v1/`. |

---

## 3. Stretch — Pagination & Filtering (Breaking vs Non-Breaking)

Examples:
- `GET /api/v1/books?page=1&per_page=20`
- `GET /api/v1/loans?status=overdue&page=1&per_page=20`

Adding optional query parameters like `?page=`, `?per_page=`, and `?status=` to an existing `/api/v1/` endpoint is **NON-BREAKING** because existing clients that omit those parameters still call the same URL and receive a valid default response.

---

## 4. Reflection

A top-level `GET /api/v1/loans/<id>` (or `PATCH /api/v1/loans/<id>`) route is useful because a librarian checking in a returned book by loan ID might not have the member's ID handy. Clients use the nested `/api/v1/members/3/loans` route when viewing or creating loans for a specific member, and use `/api/v1/loans/<id>` when acting directly on a known loan.

