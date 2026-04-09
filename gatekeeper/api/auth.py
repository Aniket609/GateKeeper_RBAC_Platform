"""
Authentication API endpoints.

Provides JWT-based login functionality.
"""

from fastapi import APIRouter, HTTPException, status

from gatekeeper.schemas.auth import LoginRequest, LoginResponse
from gatekeeper.services.auth_service import AuthServiceDep

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse, status_code=status.HTTP_200_OK)
async def login(request: LoginRequest, auth_service: AuthServiceDep) -> LoginResponse:
    """
    Authenticate user and return JWT access token.

    Args:
        request: Login credentials containing username and password.

    Returns:
        LoginResponse with access token, user ID, and role.

    Raises:
        HTTPException: If credentials are invalid.
    """
    result = await auth_service.authenticate(request.username, request.password)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    access_token, token_data = result
    return LoginResponse(
        access_token=access_token,
        user_id=token_data.user_id,
        role=token_data.role,
    )
