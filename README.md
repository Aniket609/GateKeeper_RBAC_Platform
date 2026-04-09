# GateKeeper RBAC Execution Platform

FastAPI-based backend service implementing JWT authentication, Role-Based Access Control (RBAC), and background task execution.

## Features

- **JWT Authentication** - Secure token-based auth
- **RBAC** - Four roles: admin, manager, operator, viewer
- **Background Tasks** - In-process async task execution without blocking the request/response cycle

## Setup

### Docker

```bash
docker build -t gatekeeper .
docker run -p 8000:8000 gatekeeper
```

Server runs at `http://localhost:8000`

### Local Verification with Uvicorn

If you prefer to run the service locally instead of Docker:

```bash
python -m venv venv
./venv/Scripts/python.exe -m pip install -r requirements.txt
./venv/Scripts/python.exe -m uvicorn gatekeeper.main:app --host 0.0.0.0 --port 8000 --reload
```

Once the server is running, verify it using:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/auth/login -H "Content-Type: application/json" -d "{\"username\":\"admin\",\"password\":\"password123\"}"
```

Interactive API docs are available at `http://localhost:8000/docs`

### Swagger UI Verification Guide

The API can be exercised end-to-end from Swagger UI at `http://localhost:8000/docs`.

1. Authenticate

- Open `POST /auth/login`
- Click `Try it out`
- Use one of the pre-seeded users:

```json
{
  "username": "admin",
  "password": "password123"
}
```

- For role-specific checks, log in again with the relevant user:

```json
{
  "username": "manager",
  "password": "password123"
}
```

```json
{
  "username": "viewer",
  "password": "password123"
}
```

- Execute the request and copy the `access_token` from the response

2. Authorize Swagger UI

- Click the `Authorize` button near the top of the page
- Paste only the token value from the login response
- Do not include the `Bearer ` prefix manually

3. Test `GET /users/`

- Use an `admin` or `manager` token
- Execute `GET /users/`
- Expected result: `200 OK` with the four seeded users (`admin`, `manager`, `operator`, `viewer`)

4. Test `POST /users/`

- Use an `admin` token
- Open `POST /users/` and click `Try it out`
- Example request body:

```json
{
  "username": "newuser",
  "password": "newpass123",
  "role": "viewer",
  "email": "newuser@test.com"
}
```

- Expected result: `201 Created` with the new user in the response

5. Test `POST /tasks/execute`

- Log in as `manager` because task execution is manager-only
- Re-authorize Swagger UI with the manager token
- Open `POST /tasks/execute`
- Example request body:

```json
{
  "name": "my-background-task"
}
```

- Expected result: `202 Accepted` with a task in `pending` state
- Wait about 2 seconds for the background task to complete

6. Test `GET /tasks/{task_id}`

- Use the task ID returned by `POST /tasks/execute`
- Any authenticated role can access this endpoint
- Expected result: `200 OK` with task status and result

### Useful Authorization Checks

- `POST /tasks/execute` with an `admin` token should return `403 Forbidden`
- `POST /tasks/execute` with a `viewer` token should return `403 Forbidden`
- `GET /users/` without authentication should return `401 Unauthorized`

## API Endpoints

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | /auth/login | Public | Get JWT token |
| POST | /users/ | Admin | Create user |
| GET | /users/ | Admin, Manager | List users |
| POST | /tasks/execute | Manager | Create background task |
| GET | /tasks/{task_id} | Authenticated | Get task status |
| GET | /health | Public | Health check |

## Pre-seeded Users

All users have password: `password123`

| Username | Role |
|----------|------|
| admin | admin |
| manager | manager |
| operator | operator |
| viewer | viewer |

## Role Permissions

| Role | Permissions |
|------|-------------|
| **admin** | Create users, list users, view tasks |
| **manager** | List users, execute tasks, view tasks |
| **operator** | View tasks |
| **viewer** | View tasks |

## Implementation Notes

- The service uses an in-memory store so the assignment can be run and evaluated quickly without external infrastructure.
- Background work is implemented with FastAPI `BackgroundTasks`, which satisfies the assignment requirement for asynchronous execution and task-status polling.
- Routes use dependency injection for authorization and service access to keep API, business, and storage concerns separated.

## Architecture

```text
gatekeeper/
├── api/          # Route definitions
├── core/         # Auth, config, dependencies
├── db/           # In-memory storage
├── models/       # Internal data structures
├── schemas/      # Pydantic request/response models
├── services/     # Business logic
└── main.py       # App entrypoint
```

## Running Tests

```bash
./venv/Scripts/python.exe -m pytest tests/ -v
```
