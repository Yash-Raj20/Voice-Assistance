"""
Auth Schemas — Pydantic I/O contracts for authentication endpoints.

Separating schemas from models ensures:
- The API surface can change independently from the DB schema.
- Sensitive fields (hashed_password) are never accidentally serialized.
- Clear validation rules at the HTTP boundary.
"""

from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# ─── Requests ────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    """Payload for POST /api/v1/auth/register"""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=100)


class LoginRequest(BaseModel):
    """Payload for POST /api/v1/auth/login"""

    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    """Payload for POST /api/v1/auth/refresh"""

    refresh_token: str


# ─── Responses ───────────────────────────────────────────────────────────────

class TokenResponse(BaseModel):
    """Token pair returned on successful login or refresh."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """Public user representation. Never includes sensitive fields."""

    id: str
    email: str
    full_name: str
    is_active: bool
    is_verified: bool
    avatar_url: Optional[str] = None


class AuthResponse(BaseModel):
    """Combined auth + user info returned on successful login/register."""

    tokens: TokenResponse
    user: UserResponse


# ─── Internal ────────────────────────────────────────────────────────────────

class TokenPayload(BaseModel):
    """Decoded JWT payload structure."""

    sub: str  # user ID
    type: str  # "access" or "refresh"
    exp: int
    iat: int
