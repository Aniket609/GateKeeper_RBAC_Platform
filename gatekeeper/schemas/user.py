"""
Pydantic schemas for user request/response models.
"""

from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

from gatekeeper.models.user import Role


class UserCreate(BaseModel):
    """Request model for creating a new user."""
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1)
    role: Role
    email: Optional[str] = None


class UserResponse(BaseModel):
    """Response model for user data."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    role: Role
    email: Optional[str] = None