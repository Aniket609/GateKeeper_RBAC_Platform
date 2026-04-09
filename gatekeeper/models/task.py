"""
Task data models and status definitions.
"""

from enum import Enum
from typing import Any, NotRequired, TypedDict


class TaskStatus(str, Enum):
    """Task execution states."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskDict(TypedDict):
    """Task dictionary structure for internal storage."""
    id: str
    name: str
    status: TaskStatus
    created_by: str
    created_at: float
    result: NotRequired[Any]
    error: NotRequired[str]