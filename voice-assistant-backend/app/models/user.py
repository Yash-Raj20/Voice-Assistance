"""
User Document Model

Defines the MongoDB collection schema for application users using Beanie ODM.
Passwords are never stored; only bcrypt hashes are persisted.
"""

from datetime import UTC, datetime
from typing import Optional

from beanie import Document, Indexed
from pydantic import EmailStr, Field


class User(Document):
    """
    MongoDB document representing an application user.

    Collection: users
    Indexes:
        - email (unique) for login lookups
        - created_at for sorting/pagination
    """

    email: Indexed(EmailStr, unique=True)  # type: ignore[valid-type]
    hashed_password: str
    full_name: str = Field(min_length=1, max_length=100)
    is_active: bool = True
    is_verified: bool = False
    avatar_url: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    last_login_at: Optional[datetime] = None

    class Settings:
        name = "users"
        use_state_management = True

    def touch(self) -> None:
        """Update the updated_at timestamp. Call before saving changes."""
        self.updated_at = datetime.now(UTC)
