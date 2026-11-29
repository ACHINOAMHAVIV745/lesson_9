# Team Task Manager API

REST API for managing development team tasks, built with **FastAPI**, **PostgreSQL** and **SQLAlchemy**.
Includes user registration and login with password hashing, JWT authentication on every call,
role-based permissions (admin / secretary / user), and Alembic migrations.

## Setup

1. Install PostgreSQL and make sure it is running.
2. Create a `.env` file in the project folder:

```
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/task_manager
SECRET_KEY=any-long-random-secret-string
```

3. Run:

```bash
pip install -r requirements.txt
python create_database.py
alembic upgrade head
python create_admin.py
uvicorn main:app --reload
```

`create_database.py` creates the database (once), `alembic upgrade head` creates the tables,
and `create_admin.py` creates the first admin user (`admin@example.com` / `Admin123!`).

Swagger UI: http://127.0.0.1:8000/docs

## How to access the API

Every call except `/register` and `/auth/login` requires a JWT.

1. Log in with `POST /auth/login`:
   ```json
   {"email": "admin@example.com", "password": "Admin123!"}
   ```
   The response contains `access_token`.
2. Send the token on every call in the header: `Authorization: Bearer <access_token>`
3. In Swagger UI: click **Authorize**, paste the token (without the word `Bearer`), and all calls will send it.

To create a new user: `POST /register` (`name`, `email`, `userName`, `password`).
Registration always gives the `user` role.

## Roles and permissions

| Role | Permissions |
|------|-------------|
| admin | Full access to everything |
| secretary | Can read all data, read only (any write returns 403) |
| user | Can access only their own data |

Only an admin can change a user's role: `PUT /users/{id}/role` with `{"role": "secretary"}`.
To create a secretary: register a user, then log in as admin and change that user's role.

Status codes:
- `401` - missing or invalid JWT
- `403` - the role does not allow the action, or the data belongs to another user

## Endpoints

| Resource | Endpoints |
|----------|-----------|
| Auth     | `POST /register`, `POST /auth/login` |
| Users    | `POST /users` (admin), `GET /users`, `GET /users/{id}`, `PUT /users/{id}/role` (admin), `DELETE /users/{id}` (admin) |
| Projects | `POST /projects`, `GET /projects`, `GET /projects/{id}` |
| Tasks    | `POST /tasks`, `GET /tasks`, `GET /tasks/{id}`, `PUT /tasks/{id}`, `DELETE /tasks/{id}` |
| Comments | `POST /comments`, `GET /comments`, `GET /comments/{id}`, `DELETE /comments/{id}` |

## Data Model

- **users**: id, name, email, userName, password (hashed), role, is_active, created_at
- **projects**: id, name, description, owner_id, created_at
- **tasks**: id, title, description, status (todo / in_progress / done), priority (low / medium / high), user_id (owner), project_id, due_date, estimated_hours, created_at
- **comments**: id, content, task_id, user_id, created_at

## Migrations

After changing `models.py`:

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```