"""
Conversation Document Model

A Conversation is a logical session grouping a sequence of messages between
a user and the AI assistant. Think of it as a "chat thread."
"""

from datetime import UTC, datetime
from typing import Optional

from beanie import Document, Link
from pydantic import Field

from app.models.user import User


class Conversation(Document):
    """
    MongoDB document representing a conversation thread.

    Collection: conversations
    """

    user: Link[User]
    title: str = Field(default="New Conversation", max_length=200)
    is_archived: bool = False
    message_count: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    last_message_at: Optional[datetime] = None

    class Settings:
        name = "conversations"
        use_state_management = True

    def touch(self) -> None:
        self.updated_at = datetime.now(UTC)
