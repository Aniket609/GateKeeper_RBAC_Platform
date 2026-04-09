"""
FastAPI dependency injection utilities for authentication and authorization.

Provides reusable dependencies for JWT verification and role-based access control.
"""

from typing import Annotated, Sequence

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from gatekeeper.core.auth import TokenData, verify_token

security = HTTPBearer()

RequiredRoles = Annotated[Sequence[str], "Required roles for access"]


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)]
) -> TokenData:
    """
    Extract and verify the current user from JWT token.

    Args:
        credentials: HTTP Authorization Bearer credentials.

    Returns:
        TokenData containing user_id and role.

    Raises:
        HTTPException: If token is invalid.
    """
    return verify_token(credentials.credentials)


UserDep = Annotated[TokenData, Depends(get_current_user)]


def require_roles(roles: RequiredRoles):
    """
    Create a dependency that checks if the current user has one of the required roles.

    Args:
        roles: List of allowed role names.

    Returns:
        A dependency function that validates role membership.
    """
    async def role_checker(current_user: UserDep) -> TokenData:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user
    return role_checker


AdminDep = Annotated[TokenData, Depends(require_roles(["admin"]))]
AdminManagerDep = Annotated[TokenData, Depends(require_roles(["admin", "manager"]))]
ManagerDep = Annotated[TokenData, Depends(require_roles(["manager"]))]
AuthenticatedDep = Annotated[TokenData, Depends(get_current_user)]
