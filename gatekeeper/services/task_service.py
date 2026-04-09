"""
Task service providing background task execution and management.

Handles task creation, async execution, and status retrieval.
"""

import asyncio
import time
from typing import Any, Annotated, Optional

from fastapi import Depends

from gatekeeper.db.store import InMemoryStore, get_store
from gatekeeper.models.task import TaskDict, TaskStatus


class TaskService:
    """Service for handling background task operations."""

    def __init__(self, store: InMemoryStore) -> None:
        self._store = store

    async def execute_task(self, task_id: str) -> None:
        """
        Execute a background task asynchronously.

        Updates task status through pending -> running -> completed/failed states.

        Args:
            task_id: ID of the task to execute.
        """
        task = self._store.get_task(task_id)
        if not task:
            return

        self._store.update_task(task_id, TaskStatus.RUNNING)

        try:
            await asyncio.sleep(2)
            result = {"message": f"Task {task_id} completed successfully", "output": "Done"}
            self._store.update_task(task_id, TaskStatus.COMPLETED, result=result)
        except Exception as e:
            self._store.update_task(task_id, TaskStatus.FAILED, error=str(e))

    async def create_task(self, name: str, created_by: str) -> TaskDict:
        """
        Create a new task with pending status.

        Args:
            name: Task name/description.
            created_by: User ID of the creator.

        Returns:
            Created task dictionary.
        """
        task = self._store.create_task(name, created_by)
        task["created_at"] = time.time()
        return task

    async def get_task(self, task_id: str) -> Optional[TaskDict]:
        """Get task by ID."""
        return self._store.get_task(task_id)


def get_task_service(store: Annotated[InMemoryStore, Depends(get_store)]) -> TaskService:
    """FastAPI dependency for injecting TaskService."""
    return TaskService(store)


TaskServiceDep = Annotated[TaskService, Depends(get_task_service)]

task_service = TaskService(get_store())
