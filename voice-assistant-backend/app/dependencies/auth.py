"""
Dependency Injection — Auth Dependencies

FastAPI dependencies that extract and validate the current user
from the Authorization Bearer token on protected endpoints.

Usage:
    @router.get("/me")
    async def get_me(current_user: CurrentUser) -> UserResponse:
        ...
"""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.auth.jwt import decode_token
from app.core.logging import get_logger
from app.models.user import User

logger = get_logger(__name__)

_bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(_bearer_scheme),
    ],
) -> User:
    """
    Extract and validate the JWT access token from the Authorization header.

    Returns:
        The authenticated User document.

    Raises:
        401 UNAUTHORIZED: If token is missing, invalid, or expired.
        404 NOT_FOUND: If the user no longer exists in the database.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_token(credentials.credentials)

    if payload is None or payload.type != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = await User.get(payload.sub)

    if user is None:
        logger.warning("Token valid but user not found", user_id=payload.sub)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive.",
        )

    return user


# Type alias for cleaner route signatures
CurrentUser = Annotated[User, Depends(get_current_user)]
