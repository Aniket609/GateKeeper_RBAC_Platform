"""
Pydantic schemas for task request/response models.
"""

from typing import Any, Optional
from pydantic import BaseModel, Field

from gatekeeper.models.task import TaskStatus


class TaskCreate(BaseModel):
    """Request model for creating a new task."""
    name: str = Field(..., min_length=1, max_length=200)


class TaskResponse(BaseModel):
    """Response model for task data including status and result."""
    id: str
    name: str
    status: TaskStatus
    created_by: str
    created_at: float
    result: Optional[Any] = None
    error: Optional[str] = None