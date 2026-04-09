"""
User data models and role definitions.
"""

from enum import Enum
from typing import NotRequired, TypedDict


class Role(str, Enum):
    """User roles for RBAC."""
    ADMIN = "admin"
    MANAGER = "manager"
    OPERATOR = "operator"
    VIEWER = "viewer"


class UserDict(TypedDict):
    """User dictionary structure for internal storage."""
    id: str
    username: str
    password_hash: str
    role: Role
    email: NotRequired[str]