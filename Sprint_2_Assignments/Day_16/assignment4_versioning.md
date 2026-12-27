# Versioning and Breaking Changes — Book API

Reference API: the `/api/v1` library from Assignment 3 (`/api/v1/books`, `/api/v1/members`, `/api/v1/loans`).

## 1. Classify each change

| Change | Classification | Justification |
|---|---|---|
| (a) Add an optional `publisher` field to the book response | **NON-BREAKING** | Adding a new optional field is additive — clients that ignore unknown fields keep working unchanged. |
| (b) Rename `title` to `book_title` | **BREAKING** | Removing `title` breaks every client that reads the old field name, so the response contract changes incompatibly. |
| (c) Add a new `GET /api/v1/books/{id}/reviews` endpoint | **NON-BREAKING** | A brand-new endpoint adds capability without changing any existing URL, payload, or status code. |
| (d) Change `available` from a boolean to a string enum | **BREAKING** | The field's type changes from `true`/`false` to a string, so clients that compare or parse it as a boolean receive an incompatible value. |

Non-breaking changes (a) and (c) ship inside `/api/v1`; only (b) and (d) need a new major version.

## 2. Migration for the breaking changes

Both (b) and (d) alter the book representation, so they ship together in `/api/v2` and consumers migrate only once. The path shape is unchanged — only the version segment differs, because these are representation changes, not new resources.

### (b) Rename `title` → `book_title`

- **v2 URL:** `GET /api/v2/books/{id}` (and `/api/v2/books`; request bodies for `POST`/`PATCH` accept `book_title` too).
- **Deprecation plan:** `/api/v1` keeps serving the old `title` field unchanged for 12 months after `/api/v2` goes live, with both versions running side by side the whole time. Announce the sunset in the changelog and migration guide, add `Deprecation` and `Sunset` headers to v1 responses (RFC 8594/9745), and email registered consumers at 12, 6, and 1 months before the cutoff.

### (d) `available`: boolean → string enum

- **v2 URL:** `GET /api/v2/books/{id}` (and `/api/v2/books`), with `available` returning values such as `"available"`, `"on_loan"`, and `"lost"`.
- **Deprecation plan:** `/api/v1` continues to return the boolean `available` for the same 12-month overlap while v2 returns the enum, so no client is forced to migrate on day one. Communicate through the same changelog, migration guide, `Deprecation`/`Sunset` headers, and 12/6/1-month consumer emails, keeping a small boolean compatibility shim for any first-party client that still needs it.

## 3. Why start at `/api/v1` even with no v2 planned

The version prefix is nearly free now — one extra path segment — but retrofitting it later means every existing client, script, and test has to change its URLs at once. Declaring `/api/v1` up front turns the current response shapes into a stable contract that can be relied on rather than guessed at. It also gives the team a safe place to make breaking changes later: `/api/v2` can ship while `/api/v1` keeps serving old clients, instead of choosing between freezing the API forever and breaking users. Even a learning or internal Flask API tends to grow consumers — dashboards, notebooks, teammates' scripts — and the prefix makes the compatibility promise explicit. Skipping it saves a few characters today and costs a coordinated breaking migration tomorrow.
