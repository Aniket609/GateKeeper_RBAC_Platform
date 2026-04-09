"""
Health check API endpoint.

Provides a simple health check for monitoring service availability.
"""

from fastapi import APIRouter, status
from pydantic import BaseModel

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    status: str


@router.get("/health", response_model=HealthResponse, status_code=status.HTTP_200_OK)
async def health_check() -> HealthResponse:
    """
    Check service health status.

    Returns:
        HealthResponse with status "healthy".
    """
    return HealthResponse(status="healthy")
