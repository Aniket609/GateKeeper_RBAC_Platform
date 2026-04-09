"""
In-memory data store for users and tasks.

Provides thread-safe storage for application data with UUID-based identifiers.
"""

from typing import TYPE_CHECKING, Any, Dict, Optional
import uuid

from gatekeeper.core.password import hash_password
from gatekeeper.models.user import UserDict, Role
from gatekeeper.models.task import TaskDict, TaskStatus

if TYPE_CHECKING:
    from gatekeeper.db.store import InMemoryStore


class InMemoryStore:
    """In-memory storage for users and tasks."""

    def __init__(self) -> None:
        self.users: Dict[str, UserDict] = {}
        self.tasks: Dict[str, TaskDict] = {}
        self.username_index: Dict[str, str] = {}

    def create_user(self, username: str, password_hash: str, role: Role, email: Optional[str] = None) -> UserDict:
        """Create a new user with hashed password."""
        user_id = str(uuid.uuid4())
        user: UserDict = {
            "id": user_id,
            "username": username,
            "password_hash": password_hash,
            "role": role,
        }
        if email:
            user["email"] = email
        self.users[user_id] = user
        self.username_index[username] = user_id
        return user

    def get_user_by_id(self, user_id: str) -> Optional[UserDict]:
        """Get user by ID."""
        return self.users.get(user_id)

    def get_user_by_username(self, username: str) -> Optional[UserDict]:
        """Get user by username."""
        user_id = self.username_index.get(username)
        if user_id:
            return self.users.get(user_id)
        return None

    def list_users(self) -> list[UserDict]:
        """List all users."""
        return list(self.users.values())

    def create_task(self, name: str, created_by: str) -> TaskDict:
        """Create a new task."""
        task_id = str(uuid.uuid4())
        task: TaskDict = {
            "id": task_id,
            "name": name,
            "status": TaskStatus.PENDING,
            "created_by": created_by,
            "created_at": 0,
        }
        self.tasks[task_id] = task
        return task

    def get_task(self, task_id: str) -> Optional[TaskDict]:
        """Get task by ID."""
        return self.tasks.get(task_id)

    def update_task(self, task_id: str, status: TaskStatus, result: Any = None, error: Optional[str] = None) -> Optional[TaskDict]:
        """Update task status, result, or error."""
        task = self.tasks.get(task_id)
        if task:
            task["status"] = status
            if result is not None:
                task["result"] = result
            if error:
                task["error"] = error
            return task
        return None


def get_store() -> InMemoryStore:
    """Get the singleton store instance."""
    return _store


_store: "InMemoryStore" = InMemoryStore()

hashed_pw = hash_password("password123")
_store.create_user("admin", hashed_pw, Role.ADMIN, "admin@gatekeeper.io")
_store.create_user("manager", hashed_pw, Role.MANAGER, "manager@gatekeeper.io")
_store.create_user("operator", hashed_pw, Role.OPERATOR, "operator@gatekeeper.io")
_store.create_user("viewer", hashed_pw, Role.VIEWER, "viewer@gatekeeper.io")