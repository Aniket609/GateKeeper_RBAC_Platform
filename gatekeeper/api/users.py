"""
User management API endpoints.

Provides endpoints for creating and listing users with role-based access control.
"""

from fastapi import APIRouter, HTTPException, status

from gatekeeper.core.dependencies import AdminDep, AdminManagerDep
from gatekeeper.schemas.user import UserCreate, UserResponse
from gatekeeper.services.user_service import UserServiceDep

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate, _: AdminDep, user_service: UserServiceDep
) -> UserResponse:
    """
    Create a new user.

    Requires admin role.

    Args:
        user_data: User creation data including username, password, role, and optional email.

    Returns:
        UserResponse with created user details.

    Raises:
        HTTPException: If username already exists.
    """
    try:
        user = await user_service.create_user(user_data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return UserResponse(id=user["id"], username=user["username"], role=user["role"], email=user.get("email"))


@router.get("/", response_model=list[UserResponse], status_code=status.HTTP_200_OK)
async def list_users(_: AdminManagerDep, user_service: UserServiceDep) -> list[UserResponse]:
    """
    List all users.

    Requires admin or manager role.

    Returns:
        List of UserResponse objects.
    """
    users = await user_service.list_users()
    return [
        UserResponse(id=u["id"], username=u["username"], role=u["role"], email=u.get("email"))
        for u in users
    ]
