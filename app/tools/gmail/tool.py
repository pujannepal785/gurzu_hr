from typing import Any

from app.tools.base import BaseTool, ToolDefinition, ToolAction
from app.registry.tool_registry import ToolRegistry
from app.tools.gmail.actions import (
    set_gmail_token,
    get_inbox_status,
    list_emails,
    read_email,
    search_emails,
    send_email,
    get_email_thread,
    mark_email,
    list_labels,
)


@ToolRegistry.register
class GmailTool(BaseTool):
    """
    Gmail integration via Google OAuth2.

    Credentials shape: { token_json: "<serialized Google OAuth2 token>" }
    Token is obtained via Google OAuth consent flow and stored in MongoDB.
    """

    @classmethod
    def definition(cls) -> ToolDefinition:
        return ToolDefinition(
            name="gmail",
            display_name="Gmail",
            description="Read, search, send, and manage emails via Gmail (Google OAuth2)",
            auth_type="oauth2",
            actions=[
                ToolAction(
                    name="get_inbox_status",
                    description="Get Gmail inbox status: unread count and recent emails",
                    parameters={"type": "object", "properties": {}, "required": []},
                ),
                ToolAction(
                    name="list_emails",
                    description="List emails from a Gmail label/folder",
                    parameters={
                        "type": "object",
                        "properties": {
                            "label":       {"type": "string", "default": "INBOX", "description": "Gmail label: INBOX, SENT, SPAM, TRASH, STARRED"},
                            "max_results": {"type": "integer", "default": 10},
                            "unread_only": {"type": "boolean", "default": False},
                            "query":       {"type": "string", "default": "", "description": "Gmail search query"},
                        },
                        "required": [],
                    },
                ),
                ToolAction(
                    name="read_email",
                    description="Read the full content of a specific email by its ID",
                    parameters={
                        "type": "object",
                        "properties": {
                            "email_id": {"type": "string"},
                        },
                        "required": ["email_id"],
                    },
                ),
                ToolAction(
                    name="search_emails",
                    description="Search emails using Gmail search syntax",
                    parameters={
                        "type": "object",
                        "properties": {
                            "query":       {"type": "string", "description": "e.g. 'from:alice@example.com subject:invoice'"},
                            "max_results": {"type": "integer", "default": 10},
                        },
                        "required": ["query"],
                    },
                ),
                ToolAction(
                    name="send_email",
                    description="Send an email via Gmail",
                    parameters={
                        "type": "object",
                        "properties": {
                            "to":      {"type": "string"},
                            "subject": {"type": "string"},
                            "body":    {"type": "string"},
                            "cc":      {"type": "string", "default": ""},
                            "bcc":     {"type": "string", "default": ""},
                        },
                        "required": ["to", "subject", "body"],
                    },
                ),
                ToolAction(
                    name="get_email_thread",
                    description="Get all messages in an email conversation thread",
                    parameters={
                        "type": "object",
                        "properties": {
                            "thread_id": {"type": "string"},
                        },
                        "required": ["thread_id"],
                    },
                ),
                ToolAction(
                    name="mark_email",
                    description="Mark an email as read, unread, starred, unstarred, or archived",
                    parameters={
                        "type": "object",
                        "properties": {
                            "email_id": {"type": "string"},
                            "action":   {"type": "string", "enum": ["read", "unread", "star", "unstar", "archive"]},
                        },
                        "required": ["email_id", "action"],
                    },
                ),
                ToolAction(
                    name="list_labels",
                    description="List all Gmail labels and folders",
                    parameters={"type": "object", "properties": {}, "required": []},
                ),
            ],
        )

    def execute(self, action: str, params: dict, credentials: dict) -> Any:
        set_gmail_token(credentials["token_json"])
        match action:
            case "get_inbox_status": return get_inbox_status.invoke({})
            case "list_emails":      return list_emails.invoke(params)
            case "read_email":       return read_email.invoke(params)
            case "search_emails":    return search_emails.invoke(params)
            case "send_email":       return send_email.invoke(params)
            case "get_email_thread": return get_email_thread.invoke(params)
            case "mark_email":       return mark_email.invoke(params)
            case "list_labels":      return list_labels.invoke({})
            case _:
                raise ValueError(f"Unknown action '{action}' for GmailTool.")

    def validate_credentials(self, credentials: dict) -> bool:
        return "token_json" in credentials and bool(credentials["token_json"])
