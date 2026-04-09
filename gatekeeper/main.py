"""
GateKeeper RBAC Execution Platform.

FastAPI-based backend service implementing JWT authentication,
Role-Based Access Control (RBAC), and background task execution.
"""

from fastapi import FastAPI

from gatekeeper.api import auth, health, tasks, users

app = FastAPI(
    title="GateKeeper RBAC Execution Platform",
    description="JWT-based RBAC with background task execution",
    version="1.0.0",
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tasks.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)