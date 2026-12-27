# RESTful URL Design — Library System

A URL scheme for a library that lends **books** to **members** through **loans**.

## Conventions

- **Versioned prefix:** every URL starts with `/api/v1/`. Only breaking changes bump the major version; additive fields and new endpoints stay inside `v1`.
- **Nouns, not verbs:** the path names a resource; the HTTP method supplies the action.
- **Plural collection names:** `/books`, `/members`, `/loans`.
- **Identity lives in the path:** `/books/{bookId}`, never `?id=`.
- **Query strings filter or page a collection:** `/books?author=asimov`, `/members/{memberId}/loans?status=active`. They never select an action.
- **JSON in, JSON out**, except `204 No Content` responses.

## Resource URLs

| Method | URL | Purpose | Status code |
|---|---|---|---|
| GET | `/api/v1/books` | List all books (filterable/paged) | 200 OK |
| GET | `/api/v1/books/{bookId}` | Get one book | 200 OK |
| POST | `/api/v1/books` | Create a book | 201 Created |
| PATCH | `/api/v1/books/{bookId}` | Update fields on a book (e.g. title, shelf) | 200 OK |
| DELETE | `/api/v1/books/{bookId}` | Delete a book | 204 No Content |
| GET | `/api/v1/members` | List all members | 200 OK |
| GET | `/api/v1/members/{memberId}` | Get one member | 200 OK |
| POST | `/api/v1/members` | Create a member | 201 Created |
| PATCH | `/api/v1/members/{memberId}` | Update fields on a member (e.g. email, phone) | 200 OK |
| DELETE | `/api/v1/members/{memberId}` | Delete a member | 204 No Content |
| GET | `/api/v1/loans` | List all loans | 200 OK |
| GET | `/api/v1/loans/{loanId}` | Get one loan | 200 OK |
| POST | `/api/v1/loans` | Create a loan (check out a book) | 201 Created |
| PATCH | `/api/v1/loans/{loanId}` | Update a loan (e.g. extend the due date) | 200 OK |
| DELETE | `/api/v1/loans/{loanId}` | Close a loan (return the book) | 204 No Content |
| GET | `/api/v1/members/{memberId}/loans` | List every loan for one member | 200 OK |
| GET | `/api/v1/members/{memberId}/loans?status=active` | List one member's active loans | 200 OK |
| GET | `/api/v1/books/{bookId}/loans` | List the loan history for one book | 200 OK |

### Notes on the table

- `POST` returns `201 Created` with a `Location: /api/v1/books/{bookId}` header pointing at the new resource.
- `DELETE` returns `204 No Content`: the resource is gone, so there is nothing to return.
- Errors use the same URLs: `404 Not Found` for a missing id, `400 Bad Request` for unparseable input, `409 Conflict` when trying to delete a book that still has an active loan or to check out a book that is already on loan, and `422 Unprocessable Content` for well-formed but invalid fields.
- The nested URLs are read-only views. Writes go to the canonical `/api/v1/loans` collection so a loan has exactly one owner URL and is never created twice through two different paths.

## Why PATCH instead of PUT

I use **PATCH** because this domain updates individual fields rather than replacing whole resources — correcting a book's title or shelf, changing a member's phone number, extending a loan's due date. `PUT` means "replace the entire representation," so a client that sent only `{"phone": "..."}` would implicitly erase every field it omitted. `PATCH` matches the partial change the client actually intends, and repeating the same patch still leaves the server in the same state (PATCH is idempotent when written that way). If a full replacement ever becomes a real requirement, `PUT /api/v1/books/{bookId}` can be added alongside it.

## Bad scheme, corrected

| Bad | Rule it violated | Corrected |
|---|---|---|
| `GET /getBooks` | The path repeats the HTTP method as the verb `get` and omits both the version prefix and a plural-noun resource. | `GET /api/v1/books` |
| `POST /addNewBook` | The path is the verb phrase `addNewBook` instead of a noun, and the version prefix is missing, even though `POST` already means "create." | `POST /api/v1/books` |
| `POST /removeBook?id=4` | It uses `POST` plus the verb `removeBook` to perform a deletion and hides the identity in a query string instead of the path. | `DELETE /api/v1/books/4` |
| `GET /book/4/getLoans` | It uses a singular resource name, appends the verb `getLoans`, and carries no version prefix instead of expressing the relationship by nesting. | `GET /api/v1/books/4/loans` |
