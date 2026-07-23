"""
Authentication API Endpoints
"""

from fastapi import APIRouter, Request, status

from app.dependencies.auth import CurrentUser
from app.schemas.auth import (
    AuthResponse,
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.schemas.common import APIResponse
from app.services.auth_service import AuthService
from app.utils.validators import validate_password_strength

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=APIResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
)
async def register(request_data: RegisterRequest) -> APIResponse[UserResponse]:
    """Register a new user."""
    if not validate_password_strength(request_data.password):
        return APIResponse(
            success=False,
            message="Password is too weak. It must be at least 8 characters and contain uppercase, lowercase, numbers, and special characters.",
        ) # type: ignore
        # Note: In a real app we'd throw a 400 validation error, returning this for simplicity.

    user = await AuthService.register_user(request_data)
    user_response = UserResponse(
        id=str(user.id),
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        is_verified=user.is_verified,
        avatar_url=user.avatar_url,
    )
    return APIResponse(success=True, message="User registered successfully", data=user_response)


@router.post("/login", response_model=APIResponse[AuthResponse])
async def login(request: Request, request_data: LoginRequest) -> APIResponse[AuthResponse]:
    """Authenticate and return tokens + user info."""
    client_ip = request.client.host if request.client else None
    device_info = request.headers.get("User-Agent")

    user, tokens = await AuthService.authenticate_user(
        request_data,
        ip_address=client_ip,
        device_info=device_info,
    )

    auth_data = AuthResponse(
        tokens=tokens,
        user=UserResponse(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            is_active=user.is_active,
            is_verified=user.is_verified,
            avatar_url=user.avatar_url,
        ),
    )
    return APIResponse(success=True, message="Login successful", data=auth_data)


@router.post("/refresh", response_model=APIResponse[TokenResponse])
async def refresh_token(
    request: Request,
    request_data: RefreshTokenRequest,
) -> APIResponse[TokenResponse]:
    """Rotate refresh token and get a new access token."""
    client_ip = request.client.host if request.client else None
    device_info = request.headers.get("User-Agent")

    tokens = await AuthService.refresh_tokens(
        request_data.refresh_token,
        ip_address=client_ip,
        device_info=device_info,
    )
    return APIResponse(success=True, message="Tokens refreshed", data=tokens)


@router.get("/me", response_model=APIResponse[UserResponse])
async def get_current_user_profile(current_user: CurrentUser) -> APIResponse[UserResponse]:
    """Get the profile of the currently authenticated user."""
    user_data = UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        full_name=current_user.full_name,
        is_active=current_user.is_active,
        is_verified=current_user.is_verified,
        avatar_url=current_user.avatar_url,
    )
    return APIResponse(success=True, message="Profile retrieved", data=user_data)
