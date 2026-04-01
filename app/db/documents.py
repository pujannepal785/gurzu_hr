from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from beanie import Document, Indexed
from pydantic import Field


# class User(Document):
#     id: UUID = Field(default_factory=uuid4)
#     email: Indexed(str, unique=True)
#     password_hash: str
#     preferred_model: str | None = None  # None = use system DEFAULT_MODEL from config
#     created_at: datetime = Field(default_factory=datetime.utcnow)

#     class Settings:
#         name = "users"


# class UserToolConnection(Document):
#     """
#     Tracks which tools a user has connected and stores their credentials.

#     credentials is a flexible dict — each tool stores whatever shape it needs:
#       - Email:    { smtp_host, smtp_port, smtp_user, smtp_password }
#       - OAuth:    { access_token, refresh_token, expires_at }
#       - API key:  { api_key }
#     No schema migration needed when adding new tools.
#     """

#     user_id: UUID
#     tool_name: str  # matches ToolDefinition.name
#     credentials: dict[str, Any]  # encrypted at rest in production
#     is_active: bool = True
#     connected_at: datetime = Field(default_factory=datetime.utcnow)

#     class Settings:
#         name = "user_tool_connections"
#         indexes = [
#             [("user_id", 1), ("tool_name", 1)],
#         ]


# class ChatMessage(Document):
#     """Single message in a chat conversation."""

#     user_id: UUID
#     role: str  # "user" | "assistant"
#     content: str
#     model_used: str | None = None  # which LLM responded
#     tool_used: str | None = None  # which tool was called, if any
#     tool_action: str | None = None  # which action within the tool
#     metadata: dict[str, Any] = {}  # tokens, latency, tool args — extensible
#     created_at: datetime = Field(default_factory=datetime.utcnow)

#     class Settings:
#         name = "chat_messages"
#         indexes = [
#             [("user_id", 1), ("created_at", -1)],
#         ]


from datetime import datetime, timezone
from uuid import uuid4
from pydantic import EmailStr, Field
from beanie import Document


class User(Document):
    """User model with authentication and Gmail integration."""

    email: EmailStr
    password_hash: str  # Hashed password
    gmail_token: str | None = None  # OAuth token (None if not connected)
    gmail_connected_at: datetime | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "users"
        indexes = ["email"]


class Session(Document):
    """User session for maintaining login state."""

    session_id: str = Field(default_factory=lambda: str(uuid4()))
    user_email: EmailStr
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at: datetime  # Session expiry

    class Settings:
        name = "sessions"
        indexes = ["session_id", "user_email"]


# Backward compatibility alias
GmailUser = User
