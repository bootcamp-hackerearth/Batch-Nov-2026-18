# Assignment 4 — Versioning and Breaking Changes

## 1. Change Classification

| Change | Classification | One-Sentence Justification |
| :--- | :--- | :--- |
| **(a)** Adding an optional `publisher` field to the book response | **NON-BREAKING** | Existing clients ignore extra JSON fields they do not read, so current code keeps working. |
| **(b)** Renaming `title` to `book_title` | **BREAKING** | Any existing client reading `book['title']` will fail with a missing-key error. |
| **(c)** Adding a new `GET /api/v1/books/<id>/reviews` endpoint | **NON-BREAKING** | Adding a brand-new endpoint does not alter any existing URL, method, or payload. |
| **(d)** Changing `available` from a boolean to a string enum | **BREAKING** | Clients expecting `true`/`false` boolean checks will break when they receive strings like `"checked_out"`. |

---

## 2. Migration & Deprecation Plan for Breaking Changes

- **Required `/api/v2/` URLs:**
  - Change **(b)** (`title` $\to$ `book_title`): `GET /api/v2/books`, `GET /api/v2/books/<id>`, `POST /api/v2/books`, `PATCH /api/v2/books/<id>`
  - Change **(d)** (`available` boolean $\to$ string enum): `GET /api/v2/books`, `GET /api/v2/books/<id>`, `PATCH /api/v2/books/<id>`
- **Deprecation Plan for `/api/v1/`:**
  - Keep `/api/v1/` running side by side with `/api/v2/` for a **90-day deprecation window** so existing clients do not break overnight.
  - Communicate the cutoff date ahead of time through release notes, developer emails, and HTTP deprecation headers on `v1` responses before shutting `v1` down.

---

## 3. Why Start at `/api/v1/` From Day One

Starting every Flask route at `/api/v1/` costs nothing today because it is just a prefix on our Blueprints. Once clients, scripts, and our Sprint 4 frontend hard-code URLs against the API, retrofitting `/v1/` onto an unversioned URL breaks every existing caller. Having `/api/v1/` in place from the first route lets us introduce `/api/v2/` cleanly alongside it if we ever need a breaking change later.

---

## 4. Stretch — Deprecation & Sunset Headers

When `/api/v2/` is live, `/api/v1/` responses can include:

```http
Deprecation: true
Sunset: Wed, 31 Mar 2027 23:59:59 GMT
```

A well-behaved client should continue processing the `v1` response normally without crashing, log a warning for developers that the endpoint is deprecated, and schedule a migration to `/api/v2/` before the `Sunset` date.

---

## 5. Reflection

From a client's point of view, renaming `title` to `book_title` is just as breaking as deleting `title` because the client program still looks up the exact key `"title"` in the JSON dictionary. When `"title"` is no longer present, Python raises a `KeyError` (and JavaScript reads `undefined`) either way.

