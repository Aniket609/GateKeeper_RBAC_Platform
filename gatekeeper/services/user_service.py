"""
User service providing user management operations.

Handles user creation, retrieval, and listing.
"""

from typing import Optional, Annotated

from fastapi import Depends
from fastapi.concurrency import run_in_threadpool

from gatekeeper.core.password import hash_password
from gatekeeper.db.store import InMemoryStore, get_store
from gatekeeper.models.user import UserDict
from gatekeeper.schemas.user import UserCreate


class UserService:
    """Service for handling user management operations."""

    def __init__(self, store: InMemoryStore) -> None:
        self._store = store

    async def create_user(self, user_data: UserCreate) -> UserDict:
        """
        Create a new user with hashed password.

        Args:
            user_data: User creation data.

        Returns:
            Created user dictionary.

        Raises:
            ValueError: If username already exists.
        """
        existing = self._store.get_user_by_username(user_data.username)
        if existing:
            raise ValueError("Username already exists")
        password_hash = await run_in_threadpool(hash_password, user_data.password)
        return self._store.create_user(
            username=user_data.username,
            password_hash=password_hash,
            role=user_data.role,
            email=user_data.email,
        )

    async def get_user(self, user_id: str) -> Optional[UserDict]:
        """Get user by ID."""
        return self._store.get_user_by_id(user_id)

    async def list_users(self) -> list[UserDict]:
        """List all users."""
        return self._store.list_users()


def get_user_service(store: Annotated[InMemoryStore, Depends(get_store)]) -> UserService:
    """FastAPI dependency for injecting UserService."""
    return UserService(store)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]

user_service = UserService(get_store())
