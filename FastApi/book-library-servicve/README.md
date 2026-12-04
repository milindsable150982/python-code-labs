# Book Library Service API

A FastAPI service for managing a library catalog, its authors and members, and book-borrowing records. The API uses SQLAlchemy for database access, Pydantic schemas for request validation, and JWT bearer tokens to protect CRUD routes.

## Features

- CRUD operations for books, authors, and members.
- Borrow and return book operations with available-copy count updates.
- JWT token generation and verification using HS256.
- SQLAlchemy database sessions and table creation from the registered models at application startup.
- Pytest tests using FastAPI's `TestClient` and test fixtures.

## Technology

- Python
- FastAPI
- SQLAlchemy
- Pydantic Settings
- PyJWT
- pytest

A dependency lockfile or requirements file is not currently included. Install the packages used by the project and the appropriate database driver for your configured database before running it.

## Configuration

The application reads configuration from `dev.env` in the current working directory. Run commands from this service directory, and keep the env file out of source control if it contains real credentials or secrets.

The settings model expects:

```env
App_UserName=your-app-user
Email=admin@example.com
Role=admin
Secret_Key=replace-with-a-long-random-secret
DatabaseUrl=your-sqlalchemy-database-url
```

Use the setting names defined in `config.py`. Do not use a real production secret in examples or commit it to the repository. On Windows, names such as `UserName` can collide with existing environment variables; `App_UserName` avoids that particular collision.

`DatabaseUrl` must be a SQLAlchemy URL supported by the installed database driver. The current database engine also passes `check_same_thread=False`, which is a SQLite-specific connection option; verify this engine configuration if using a non-SQLite database.

## Run the API

From the service directory:

```powershell
python -m uvicorn main:app --reload
```

Open the interactive API documentation at `http://127.0.0.1:8000/docs`. The health endpoint is `GET /health`.

## Authentication

`GET /getToken` returns a signed HS256 JWT with the configured username, email, role, and a 30-minute expiration. Supply the returned token as a bearer token when calling endpoints under `/books`, `/authors`, `/members`, and `/borrowings`:

```http
Authorization: Bearer <token>
```

The authentication dependency validates the signature, expiration, and configured identity claims. The token endpoint currently issues a token directly from configured values and does not authenticate a user-provided login; treat it as a simple development/demo mechanism, not a complete production login flow.

## API Endpoints

All CRUD endpoints below require a bearer token. Responses and errors are JSON unless noted otherwise.

### Health and token

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Returns `{"status": "healthy"}`. |
| `GET` | `/getToken` | Creates a configured 30-minute JWT. |

### Books

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/books/` | List books. |
| `GET` | `/books/{id}` | Get a book by ID; returns 404 if missing. |
| `POST` | `/books/` | Create a book. |
| `PUT` | `/books/{id}` | Replace the book fields; requires the full book schema. |
| `DELETE` | `/books/{id}` | Delete a book; returns 404 if missing. |

Book request fields: `title`, `author_id`, `published_year`, `genre`, and `available_copies`. Validation currently requires a publication year from 2000 through 2025, 0–50 available copies, and a genre of 25–250 characters.

Example request body:

```json
{
  "title": "Example Book",
  "author_id": 1,
  "published_year": 2024,
  "genre": "A sufficiently long genre description",
  "available_copies": 5
}
```

### Authors

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/authors/` | List authors. |
| `GET` | `/authors/{id}` | Get an author by ID. |
| `POST` | `/authors/` | Create an author. |
| `PUT` | `/authors/{id}` | Update an author; returns 404 if missing. |
| `DELETE` | `/authors/{id}` | Delete an author; returns 404 if missing. |

Author fields are `first_name`, `last_name`, and `birth_year`. Names must be 2–100 characters, and the birth year must be between 1900 and 2010.

### Members

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/members/` | List members. |
| `GET` | `/members/{id}` | Get a member by ID; returns 404 if missing. |
| `POST` | `/members/` | Create a member. |
| `PUT` | `/members/{id}` | Update a member; returns 404 if missing. |
| `DELETE` | `/members/{id}` | Delete a member; returns 404 if missing. |

Member fields are `first_name`, `last_name`, `email`, and `join_date` (an ISO date such as `2024-02-05`).

### Borrowings

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/borrowings/` | List borrowing records. |
| `GET` | `/borrowings/{id}` | Get a borrowing record; returns 404 if missing. |
| `POST` | `/borrowings/` | Create a borrowing record using `book_id` and `member_id`; records today's date and decrements available copies. |
| `PUT` | `/borrowings/` | Return a book using `book_id` and `member_id`; records today's return date and increments available copies. |
| `DELETE` | `/borrowings/{id}` | Delete a borrowing record; returns 404 if missing. |

## Validation and errors

The application converts FastAPI request-validation errors into HTTP 400 responses. Resource lookup failures generally return HTTP 404. Protected routes require a valid bearer token and can return HTTP 401 for an invalid or expired token.

## Tests

The test suite is under `Test/` and uses pytest fixtures and FastAPI's `TestClient`. The test `conftest.py` overrides database access and token verification so endpoint tests do not exercise real JWT validation.

Run the tests from the service directory:

```powershell
python -m pytest Test -v
```

Run a specific controller test module, for example:

```powershell
python -m pytest Test/controller/test_member_controller.py -v
```
