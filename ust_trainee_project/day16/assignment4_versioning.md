# Day 16 - Assignment 4: Versioning and Breaking Changes

**Study Notes Reference:** Section 6 (API Versioning)

---

## 1. Change Classification & Justification

| Proposed Change | Classification | Justification |
| :--- | :--- | :--- |
| **(a) Adding an optional `publisher` field to the book response** | **NON-BREAKING** | Well-behaved JSON clients ignore unfamiliar keys, so adding a new optional field does not disrupt existing parsing logic. |
| **(b) Renaming `title` to `book_title`** | **BREAKING** | Existing clients expecting `book["title"]` will encounter `KeyError` or `undefined` values because the expected key no longer exists in the payload. |
| **(c) Adding a new `GET /api/v1/books/<id>/reviews` endpoint** | **NON-BREAKING** | Introducing a brand-new route adds additive functionality without altering the URL, method, or payload contract of any existing `v1` endpoint. |
| **(d) Changing `available` from a boolean (`true`/`false`) to a string enum (`"available"`/`"checked_out"`)** | **BREAKING** | Changing a field's data type breaks client-side type assumptions and conditional checks (e.g., strict boolean comparisons or typed deserializers). |

---

## 2. Migration & Deprecation Plan for Breaking Changes

### Breaking Change (b): Renaming `title` to `book_title`
- **`/api/v2/` URL:** `GET /api/v2/books` and `GET /api/v2/books/<id>` (as well as `POST`/`PATCH` `/api/v2/books` accepting `book_title`).
- **Deprecation Plan:** Keep `/api/v1/books` and `/api/v1/books/<id>` running unchanged alongside `/api/v2/` for a 6-month deprecation window so existing clients continue functioning without interruption. Announce the deprecation schedule in developer release notes, API documentation, and via HTTP `Deprecation` and `Sunset` response headers on all `v1` book responses before retiring `v1`.

### Breaking Change (d): Changing `available` from `boolean` to `string` enum
- **`/api/v2/` URL:** `GET /api/v2/books` and `GET /api/v2/books/<id>` (returning `"available": "available" | "checked_out" | "reserved"`).
- **Deprecation Plan:** Maintain `/api/v1/books` returning the boolean `"available": true/false` in parallel with `/api/v2/books` for a 90-day migration period. Notify consuming teams via changelog announcements and response headers pointing to `/api/v2/books`, then sunset the `v1` endpoint once client traffic drops to zero.

---

## 3. Design Note: Why Start at `/api/v1/` From Day One

Starting our Flask REST API at `/api/v1/` tomorrow costs virtually nothing during initial setup because every Blueprint simply registers under the `/api/v1` URL prefix. In contrast, retrofitting versioning onto an unversioned `/books` or `/trainees` API later forces every existing client to coordinate a simultaneous, high-risk migration or breaks external consumers overnight. Establishing `/api/v1/` from the very first route ensures we already have a clean routing namespace ready to run `/api/v2/` side-by-side whenever a breaking schema change becomes unavoidable.

---

## 4. Stretch: `Deprecation` and `Sunset` Headers

### Header Sketch on `/api/v1/books/1` Responses
```http
HTTP/1.1 200 OK
Content-Type: application/json
Deprecation: true
Sunset: Wed, 30 Jun 2027 23:59:59 GMT
Link: </api/v2/books/1>; rel="successor-version"
```

### How a Well-Behaved Client Should React
When a client detects `Deprecation: true`, it should continue processing the `200 OK` response normally without crashing, while logging a warning or alerting maintainers with the `Sunset` cutoff date and `Link` successor URL. This gives the client engineering team advance notice to update their models and switch requests from `/api/v1/` to `/api/v2/` well before the `Sunset` timestamp when `v1` begins returning `410 Gone` or `404 Not Found`.

---

## Reflection

**Why is renaming a field just as breaking as deleting it from the client's perspective?**  
A client program looks up JSON fields by their exact string key name (for example, `data["title"]` in Python or `data.title` in JavaScript)—it has no semantic awareness that `book_title` is meant to replace `title`. From the client's code execution perspective, `title` has simply vanished from the response dictionary, causing the exact same `KeyError`, null-pointer exception, or missing UI text as if the field had been deleted completely.
