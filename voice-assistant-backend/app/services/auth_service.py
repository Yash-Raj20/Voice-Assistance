"""
Authentication Service

Contains business logic for user registration, authentication, and session management.
Keeps the API route handlers clean.
"""

from datetime import UTC, datetime, timedelta
from typing import Optional

from fastapi import HTTPException, status

from app.auth.jwt import create_access_token, create_refresh_token, decode_token
from app.auth.password import hash_password, verify_password
from app.config.settings import get_settings
from app.core.logging import get_logger
from app.models.session import Session
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse

logger = get_logger(__name__)


class AuthService:
    """Service class for authentication operations."""

    @staticmethod
    async def register_user(request: RegisterRequest) -> User:
        """
        Registers a new user.

        Raises:
            HTTPException: 400 if email is already registered.
        """
        existing_user = await User.find_one(User.email == request.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already registered.",
            )

        user = User(
            email=request.email,
            hashed_password=hash_password(request.password),
            full_name=request.full_name,
        )
        await user.insert()
        logger.info("New user registered", user_id=str(user.id))
        return user

    @staticmethod
    async def authenticate_user(
        request: LoginRequest,
        ip_address: Optional[str] = None,
        device_info: Optional[str] = None,
    ) -> tuple[User, TokenResponse]:
        """
        Authenticates a user and generates a token pair.

        Raises:
            HTTPException: 401 on invalid credentials.
        """
        user = await User.find_one(User.email == request.email)
        if not user or not verify_password(request.password, user.hashed_password):
            logger.warning("Failed login attempt", email=request.email)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password.",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive.",
            )

        user.last_login_at = datetime.now(UTC)
        await user.save()

        tokens = await AuthService._generate_token_pair(
            user=user,
            ip_address=ip_address,
            device_info=device_info,
        )
        
        logger.info("User logged in", user_id=str(user.id))
        return user, tokens

    @staticmethod
    async def refresh_tokens(
        refresh_token: str,
        ip_address: Optional[str] = None,
        device_info: Optional[str] = None,
    ) -> TokenResponse:
        """
        Rotates refresh token and issues a new access token.

        Raises:
            HTTPException: 401 if token is invalid, revoked, or expired.
        """
        payload = decode_token(refresh_token)
        if not payload or payload.type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token.",
            )

        session = await Session.find_one(Session.refresh_token_hash == refresh_token)
        if not session or session.is_revoked or session.is_expired:
            logger.warning("Attempted use of invalid/revoked session", user_id=payload.sub)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session expired or invalid. Please login again.",
            )

        user = await User.get(payload.sub)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive.",
            )

        # Revoke the old session to implement refresh token rotation
        session.is_revoked = True
        await session.save()

        # Generate new token pair
        tokens = await AuthService._generate_token_pair(
            user=user,
            ip_address=ip_address,
            device_info=device_info,
        )
        
        logger.info("Token refreshed", user_id=str(user.id))
        return tokens

    @staticmethod
    async def _generate_token_pair(
        user: User,
        ip_address: Optional[str] = None,
        device_info: Optional[str] = None,
    ) -> TokenResponse:
        """Internal helper to generate access/refresh tokens and track the session."""
        settings = get_settings()
        user_id = str(user.id)

        access_token = create_access_token(subject=user_id)
        refresh_token = create_refresh_token(subject=user_id)

        expires_at = datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)

        session = Session(
            user=user,
            refresh_token_hash=refresh_token,  # In a strict prod environment, hash this before storing
            ip_address=ip_address,
            device_info=device_info,
            expires_at=expires_at,
        )
        await session.insert()

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )
