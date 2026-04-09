import pytest
from fastapi.testclient import TestClient


class TestHealthEndpoint:
    def test_health_check(self, client: TestClient):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestAuthEndpoint:
    def test_login_success_admin(self, client: TestClient):
        response = client.post(
            "/auth/login",
            json={"username": "admin", "password": "password123"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["role"] == "admin"

    def test_login_success_manager(self, client: TestClient):
        response = client.post(
            "/auth/login",
            json={"username": "manager", "password": "password123"}
        )
        assert response.status_code == 200
        assert response.json()["role"] == "manager"

    def test_login_invalid_password(self, client: TestClient):
        response = client.post(
            "/auth/login",
            json={"username": "admin", "password": "wrongpassword"}
        )
        assert response.status_code == 401

    def test_login_invalid_username(self, client: TestClient):
        response = client.post(
            "/auth/login",
            json={"username": "nonexistent", "password": "password123"}
        )
        assert response.status_code == 401


class TestUserEndpoints:
    def test_list_users_as_admin(self, client: TestClient, admin_token: str):
        response = client.get(
            "/users/",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        users = response.json()
        assert len(users) == 4
        assert all(u["role"] in ["admin", "manager", "operator", "viewer"] for u in users)

    def test_list_users_as_manager(self, client: TestClient, manager_token: str):
        response = client.get(
            "/users/",
            headers={"Authorization": f"Bearer {manager_token}"}
        )
        assert response.status_code == 200

    def test_list_users_as_viewer(self, client: TestClient, viewer_token: str):
        response = client.get(
            "/users/",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 403

    def test_list_users_unauthenticated(self, client: TestClient):
        response = client.get("/users/")
        assert response.status_code == 401

    def test_create_user_as_admin(self, client: TestClient, admin_token: str):
        response = client.post(
            "/users/",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "username": "newuser",
                "password": "newpass123",
                "role": "viewer",
                "email": "newuser@test.com"
            }
        )
        assert response.status_code == 201
        assert response.json()["username"] == "newuser"

    def test_create_user_as_manager(self, client: TestClient, manager_token: str):
        response = client.post(
            "/users/",
            headers={"Authorization": f"Bearer {manager_token}"},
            json={
                "username": "anotheruser",
                "password": "pass123",
                "role": "viewer"
            }
        )
        assert response.status_code == 403

    def test_create_duplicate_user(self, client: TestClient, admin_token: str):
        response = client.post(
            "/users/",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "username": "admin",
                "password": "pass123",
                "role": "admin"
            }
        )
        assert response.status_code == 400


class TestTaskEndpoints:
    def test_execute_task_as_manager(self, client: TestClient, manager_token: str):
        response = client.post(
            "/tasks/execute",
            headers={"Authorization": f"Bearer {manager_token}"},
            json={"name": "test-task"}
        )
        assert response.status_code == 202
        data = response.json()
        assert data["name"] == "test-task"
        assert data["status"] == "pending"
        assert "id" in data

    def test_execute_task_as_admin(self, client: TestClient, admin_token: str):
        response = client.post(
            "/tasks/execute",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "admin-task"}
        )
        assert response.status_code == 403

    def test_execute_task_as_viewer(self, client: TestClient, viewer_token: str):
        response = client.post(
            "/tasks/execute",
            headers={"Authorization": f"Bearer {viewer_token}"},
            json={"name": "viewer-task"}
        )
        assert response.status_code == 403

    def test_execute_task_unauthenticated(self, client: TestClient):
        response = client.post(
            "/tasks/execute",
            json={"name": "anon-task"}
        )
        assert response.status_code == 401

    def test_get_task_as_authenticated(self, client: TestClient, manager_token: str):
        create_response = client.post(
            "/tasks/execute",
            headers={"Authorization": f"Bearer {manager_token}"},
            json={"name": "check-task"}
        )
        task_id = create_response.json()["id"]

        get_response = client.get(
            f"/tasks/{task_id}",
            headers={"Authorization": f"Bearer {manager_token}"}
        )
        assert get_response.status_code == 200
        assert get_response.json()["id"] == task_id

    def test_get_task_not_found(self, client: TestClient, admin_token: str):
        response = client.get(
            "/tasks/nonexistent-task-id",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 404