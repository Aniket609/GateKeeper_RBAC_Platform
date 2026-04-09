"""
Authentication service providing user authentication and token management.

Handles username/password verification and JWT token creation.
"""

from datetime import timedelta

from fastapi import Depends
from fastapi.concurrency import run_in_threadpool
from typing import Annotated

from gatekeeper.core.auth import create_access_token, TokenData
from gatekeeper.core.config import settings
from gatekeeper.core.password import verify_password
from gatekeeper.db.store import InMemoryStore, get_store


class AuthService:
    """Service for handling authentication operations."""

    def __init__(self, store: InMemoryStore) -> None:
        self._store = store

    async def authenticate(self, username: str, password: str) -> tuple[str, TokenData] | None:
        """
        Authenticate a user with username and password.

        Args:
            username: User's username.
            password: User's plain-text password.

        Returns:
            Tuple of (access_token, TokenData) if successful, None otherwise.
        """
        user = self._store.get_user_by_username(username)
        password_valid = False
        if user:
            password_valid = await run_in_threadpool(
                verify_password, password, user["password_hash"]
            )
        if user and password_valid:
            token_data = TokenData(user_id=user["id"], role=user["role"].value)
            access_token = create_access_token(
                data={"sub": user["id"], "role": user["role"].value},
                expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
            )
            return access_token, token_data
        return None

    async def get_user_by_id(self, user_id: str):
        """Get user by ID."""
        return self._store.get_user_by_id(user_id)


def get_auth_service(store: Annotated[InMemoryStore, Depends(get_store)]) -> AuthService:
    """FastAPI dependency for injecting AuthService."""
    return AuthService(store)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]

auth_service = AuthService(get_store())
