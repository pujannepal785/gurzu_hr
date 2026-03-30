from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolAction:
    """Describes a single callable action a tool exposes."""
    name: str
    description: str
    parameters: dict   # JSON Schema — used for LLM function calling


@dataclass
class ToolDefinition:
    """Static metadata about a tool. Returned by BaseTool.definition()."""
    name: str           # unique slug: "email", "basecamp", "slack"
    display_name: str   # shown in dashboard: "Email", "Basecamp"
    description: str    # shown to user and passed to LLM
    auth_type: str      # "oauth2" | "api_key" | "none"
    actions: list[ToolAction] = field(default_factory=list)


class BaseTool(ABC):
    """
    Contract that every tool plugin must implement.

    To add a new tool:
      1. Create app/tools/<toolname>/tool.py
      2. Subclass BaseTool and implement all abstract methods
      3. Decorate with @ToolRegistry.register
      4. Import in app/tools/<toolname>/__init__.py

    That is ALL. No changes to any other file.
    """

    @classmethod
    @abstractmethod
    def definition(cls) -> ToolDefinition:
        """
        Return static metadata: name, display_name, description, auth_type, actions.
        Called once at registration time.
        """
        ...

    @abstractmethod
    def execute(self, action: str, params: dict, credentials: dict) -> Any:
        """
        Execute a named action using the user's stored credentials.

        Args:
            action: one of the action names declared in definition().actions
            params: validated parameters matching the action's JSON schema
            credentials: the user's stored credentials for this tool

        Returns:
            Any serializable result

        Raises:
            ValueError: if action is unknown
        """
        ...

    @abstractmethod
    def validate_credentials(self, credentials: dict) -> bool:
        """
        Validate that the provided credentials have the required fields
        and are structurally correct (not necessarily live-checked).

        Returns:
            True if credentials are valid
        """
        ...
