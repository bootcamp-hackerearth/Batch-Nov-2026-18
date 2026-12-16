# Library API (`S2-T26` & `S2-T29`)

Flask + SQLAlchemy ORM + `Flask-Migrate` REST API for `Author`, `Book` (1-to-many), and `Member`.

## Setup

1. Copy `.env.example` to `.env` and set `DATABASE_URL` and `SECRET_KEY`.
2. Run database migrations:
   ```powershell
   flask --app run db upgrade
   ```
3. Start the server:
   ```powershell
   flask --app run run --debug
   ```
4. Test endpoints using [postman_collection.json](postman_collection.json) or run:
   ```powershell
   pytest -v
   mypy app config.py run.py
   ```

## Endpoints

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/authors` | List authors |
| `POST` | `/api/authors` | Create author |
| `GET` | `/api/authors/<id>/books` | List books by author (1-to-many) |
| `GET` | `/api/books` | List books |
| `POST` | `/api/books` | Create book (`isbn` optional) |
| `PUT` | `/api/books/<id>` | Update book |
| `DELETE` | `/api/books/<id>` | Delete book |
| `GET` | `/api/members` | List members |
| `POST` | `/api/members` | Register member (`409` duplicate email) |
