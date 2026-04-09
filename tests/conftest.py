import pytest
from fastapi.testclient import TestClient

from gatekeeper.main import app
from gatekeeper.db.store import get_store
from gatekeeper.core.password import hash_password
from gatekeeper.models.user import Role


@pytest.fixture(autouse=True)
def reset_store():
    """Reset the in-memory store before each test."""
    store = get_store()
    store.users.clear()
    store.username_index.clear()
    store.tasks.clear()

    hashed_pw = hash_password("password123")
    store.create_user("admin", hashed_pw, Role.ADMIN, "admin@test.com")
    store.create_user("manager", hashed_pw, Role.MANAGER, "manager@test.com")
    store.create_user("operator", hashed_pw, Role.OPERATOR, "operator@test.com")
    store.create_user("viewer", hashed_pw, Role.VIEWER, "viewer@test.com")
    yield


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def admin_token(client):
    response = client.post("/auth/login", json={"username": "admin", "password": "password123"})
    return response.json()["access_token"]


@pytest.fixture
def manager_token(client):
    response = client.post("/auth/login", json={"username": "manager", "password": "password123"})
    return response.json()["access_token"]


@pytest.fixture
def viewer_token(client):
    response = client.post("/auth/login", json={"username": "viewer", "password": "password123"})
    return response.json()["access_token"]