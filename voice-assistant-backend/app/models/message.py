"""
Message Document Model

Represents a single turn in a conversation — either from the user or the AI assistant.
Stores both text content and optional audio metadata for voice interactions.
"""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Optional

from beanie import Document, Link
from pydantic import Field

from app.models.conversation import Conversation


class MessageRole(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class AudioMetadata(dict):
    """Embedded metadata for voice messages."""

    duration_seconds: float
    audio_url: Optional[str] = None
    transcription_confidence: Optional[float] = None


class Message(Document):
    """
    MongoDB document representing a single message in a conversation.

    Collection: messages
    """

    conversation: Link[Conversation]
    role: MessageRole
    content: str
    audio_metadata: Optional[AudioMetadata] = None
    tokens_used: Optional[int] = None
    model_name: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    class Settings:
        name = "messages"
        use_state_management = True
