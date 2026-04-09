"""
Pydantic schemas for authentication request/response models.
"""

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Request model for user login."""
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    """Response model after successful login."""
    access_token: str
    token_type: str = "bearer"
    user_id: str
    role: str