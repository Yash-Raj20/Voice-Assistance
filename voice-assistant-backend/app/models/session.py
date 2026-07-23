"""
Session Document Model

Tracks active user sessions, specifically refresh token metadata.
This allows us to:
- Invalidate all sessions for a user on password change
- Track device/IP information for security auditing
- Implement refresh token rotation
"""

from datetime import UTC, datetime
from typing import Optional

from beanie import Document, Indexed, Link
from pydantic import Field

from app.models.user import User


class Session(Document):
    """
    MongoDB document representing an active user session.

    Collection: sessions
    """

    user: Link[User]
    refresh_token_hash: Indexed(str, unique=True)  # type: ignore[valid-type]
    device_info: Optional[str] = None
    ip_address: Optional[str] = None
    is_revoked: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    expires_at: datetime
    last_used_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    class Settings:
        name = "sessions"
        use_state_management = True

    @property
    def is_expired(self) -> bool:
        return datetime.now(UTC) > self.expires_at
