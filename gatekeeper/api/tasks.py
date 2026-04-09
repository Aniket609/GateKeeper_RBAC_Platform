"""
Background task management API endpoints.

Provides endpoints for executing and querying background tasks.
"""

from fastapi import APIRouter, BackgroundTasks, HTTPException, status

from gatekeeper.core.dependencies import AuthenticatedDep, ManagerDep
from gatekeeper.schemas.task import TaskCreate, TaskResponse
from gatekeeper.services.task_service import TaskServiceDep

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/execute", response_model=TaskResponse, status_code=status.HTTP_202_ACCEPTED)
async def execute_task(
    task_data: TaskCreate,
    background_tasks: BackgroundTasks,
    current_user: ManagerDep,
    task_service: TaskServiceDep,
) -> TaskResponse:
    """
    Execute a background task asynchronously.

    Requires manager role.

    Args:
        task_data: Task creation data including task name.
        background_tasks: FastAPI BackgroundTasks instance for async execution.
        current_user: Authenticated user making the request.

    Returns:
        TaskResponse with task details including task ID.
    """
    task = await task_service.create_task(task_data.name, current_user.user_id)
    background_tasks.add_task(task_service.execute_task, task["id"])
    return TaskResponse(**task)


@router.get("/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK)
async def get_task(
    task_id: str, _: AuthenticatedDep, task_service: TaskServiceDep
) -> TaskResponse:
    """
    Get task status and result by ID.

    Requires authentication.

    Args:
        task_id: UUID of the task to retrieve.

    Returns:
        TaskResponse with current task status and result.

    Raises:
        HTTPException: If task is not found.
    """
    task = await task_service.get_task(task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return TaskResponse(**task)
