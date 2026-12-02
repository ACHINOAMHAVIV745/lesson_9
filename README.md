# Team Task Manager

A full-stack task management system for development teams.

- **Server** (`server/`): REST API built with **FastAPI**, **PostgreSQL**, **SQLAlchemy** and **Alembic**.
  JWT authentication (access + refresh tokens), password hashing with bcrypt, and role-based
  permissions (admin / secretary / user).
- **Client** (`client/`): **React** (Vite) single-page app. Hebrew, right-to-left UI with plain CSS.
  Login, automatic token refresh, role-based pages and controls, and 401 / 403 / 404 pages.

## Project structure

```
.
├── README.md
├── .gitignore
├── server/                  FastAPI backend (run all server commands from here)
│   ├── main.py              app, CORS, endpoints and permission checks
│   ├── security.py          password hashing and JWT creation / decoding
│   ├── models.py            SQLAlchemy models
│   ├── schemas.py           Pydantic schemas
│   ├── database.py          engine and session (reads DATABASE_URL)
│   ├── create_database.py   creates the PostgreSQL database
│   ├── create_admin.py      creates the first admin user
│   ├── create_demo_users.py creates the demo secretary and user, plus sample tasks
│   ├── alembic.ini, alembic/   migrations
│   ├── requirements.txt
│   └── test_main.http       sample requests (VS Code REST Client)
└── client/                  React + Vite frontend (run all client commands from here)
    ├── index.html           lang="he" dir="rtl"
    ├── .env.example         copy to .env
    └── src/
        ├── api/             axios instance (Bearer header, auto refresh), token storage
        ├── context/         AuthProvider / useAuth (login, logout, current user)
        ├── components/      Layout, ProtectedRoute
        ├── pages/           Login, Home, Tasks, Users, 401 / 403 / 404
        └── utils/           permissions.js (what each role may see and do)
```

## Prerequisites

- Python 3.12 (the version used in development)
- Node.js and npm
- PostgreSQL, installed and running

## Running the server

All commands run from the `server/` folder.

**1. Create a virtual environment and install the dependencies**

```bash
cd server
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

**2. Create `server/.env`**

```
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/task_manager
SECRET_KEY=a-long-random-secret-string
```

| Variable | Required | Meaning |
|----------|----------|---------|
| `DATABASE_URL` | yes | PostgreSQL connection string. Without it the server and Alembic fail on start. |
| `SECRET_KEY` | yes in practice | Key used to sign JWTs. If it is missing the code falls back to a public default, which makes tokens forgeable, so always set it. |

Generate a key with: `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
`.env` is listed in `.gitignore` and must never be committed.

**3. Prepare the database**

```bash
python create_database.py     # creates the database (safe to re-run)
alembic upgrade head          # creates / updates the tables
python create_admin.py        # creates the first admin user (see "Demo users")
python create_demo_users.py   # optional: demo secretary and user, plus sample tasks
```

**4. Start the server**

```bash
uvicorn main:app --reload
```

The API runs on http://127.0.0.1:8000 and Swagger UI is at http://127.0.0.1:8000/docs.
Run it from `server/`, because the code uses imports such as `from security import ...`.

## Running the client

All commands run from the `client/` folder.

```bash
cd client
npm install
cp .env.example .env      # Windows PowerShell: Copy-Item .env.example .env
npm run dev
```

The app opens on http://localhost:5173.

`client/.env` holds the server address:

```
VITE_API_URL=http://127.0.0.1:8000
```

The server only allows CORS from `http://localhost:5173`. If you run the client on another
origin, add it to `allow_origins` in `server/main.py`.

Other client commands: `npm run build` (production build), `npm run lint`.

## Demo users

| Role | Email | Password | How it is created |
|------|-------|----------|-------------------|
| admin | `admin@example.com` | `Admin123!` | `python create_admin.py` |
| secretary | `secretary@example.com` | `Secretary123!` | `python create_demo_users.py` |
| user | `user@example.com` | `User123!` | `python create_demo_users.py` |

These credentials are for local development only. Change them before exposing the server anywhere.
Both scripts are safe to re-run: an existing user is not created again, only its role is set
(its password is never changed).

`create_demo_users.py` also creates a demo project and four sample tasks: three belong to
`user@example.com` and one to the admin. This makes the permission differences visible in the
client: the secretary and the admin see all four tasks, while the user sees only their own three.

To create a secretary or an extra user by hand instead:

1. `POST /register` with `name`, `email`, `userName`, `password` (Swagger UI: `/docs`).
2. For a secretary: log in as admin and call `PUT /users/{id}/role` with `{"role": "secretary"}`
   (or use the role selector on the **Users** page in the client).

## Authentication

- `POST /auth/login` with `{"email": "...", "password": "..."}` returns
  `{"access_token": "...", "refresh_token": "...", "token_type": "bearer"}`.
- Send the access token on every call: `Authorization: Bearer <access_token>`.
  In Swagger UI click **Authorize** and paste the token (without the word `Bearer`).
- The access token lasts **15 minutes**, the refresh token **7 days**. Each token carries a `type`
  claim, and the server rejects a refresh token used as an access token and the other way around.
- `POST /auth/refresh` with `{"refresh_token": "..."}` returns a new `{"access_token": "...", "token_type": "bearer"}`.
- The client refreshes automatically: on a 401 it requests a new access token once (shared between
  concurrent requests), retries the original request, and logs out to `/login` if the refresh fails.

Token payloads:

| Token | Claims |
|-------|--------|
| access | `sub` (user id as a string), `role`, `type: "access"`, `iat`, `exp` |
| refresh | `sub`, `type: "refresh"`, `iat`, `exp` |

The `role` in the access token is for display in the client. The server always checks permissions
against the database, so a role change takes effect immediately on the server.

## Roles and permissions

| Role | Permissions |
|------|-------------|
| admin | Full access to everything |
| secretary | Reads all data, read only (any write returns 403) |
| user | Reads and changes only their own data |

Only an admin can create or delete users and change roles.

Status codes:
- `401` - missing, invalid or expired token
- `403` - the role does not allow the action, or the data belongs to another user

### What each role sees in the client

| Page | admin | secretary | user |
|------|-------|-----------|------|
| `/tasks` | all tasks, edit and delete | all tasks, read only | own tasks, edit and delete |
| `/users` | list, change role, delete | list, read only | redirected to `/403` |

Other routes: `/login`, `/401` (login required), `/403` (no permission) and any unknown path shows `404`.
The client hides controls the server would reject (`client/src/utils/permissions.js`), but the
server is the one that enforces permissions.

## Endpoints

| Resource | Endpoints |
|----------|-----------|
| Auth     | `POST /register`, `POST /auth/login`, `POST /auth/refresh` |
| Users    | `POST /users` (admin), `GET /users`, `GET /users/{id}`, `PUT /users/{id}/role` (admin), `DELETE /users/{id}` (admin) |
| Projects | `POST /projects`, `GET /projects`, `GET /projects/{id}` |
| Tasks    | `POST /tasks`, `GET /tasks`, `GET /tasks/{id}`, `PUT /tasks/{id}`, `DELETE /tasks/{id}` |
| Comments | `POST /comments`, `GET /comments`, `GET /comments/{id}`, `DELETE /comments/{id}` |

Every call except `/register`, `/auth/login` and `/auth/refresh` requires a valid access token.
Write calls (`POST`, `PUT`, `DELETE`) are not allowed for a secretary.

## Data model

- **users**: id, name, email, userName, password (hashed), role, is_active, created_at
- **projects**: id, name, description, owner_id, created_at
- **tasks**: id, title, description, status (todo / in_progress / done), priority (low / medium / high), user_id (owner), project_id, due_date, estimated_hours, created_at
- **comments**: id, content, task_id, user_id, created_at

## Migrations

After changing `server/models.py`, from `server/`:

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```
