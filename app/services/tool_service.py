from uuid import UUID
from app.registry.tool_registry import ToolRegistry
from app.db.repositories.tool_connection_repo import ToolConnectionRepo
from app.db.documents import UserToolConnection
from app.tools.base import ToolDefinition
from app.core.exceptions import ToolNotRegisteredError, InvalidCredentialsError


class ToolService:
    """
    Handles tool connect / disconnect / list operations.
    Bridges the registry (what tools exist) with the DB (what a user has connected).
    """

    def __init__(self, connection_repo: ToolConnectionRepo):
        self.connection_repo = connection_repo

    def get_all_tools(self) -> list[ToolDefinition]:
        """All tools available in the system (from registry)."""
        return ToolRegistry.all_definitions()

    async def get_connected_tools(self, user_id: UUID) -> list[UserToolConnection]:
        """Tools the user has actively connected."""
        return await self.connection_repo.get_all_for_user(user_id)

    async def connect_tool(
        self, user_id: UUID, tool_name: str, credentials: dict
    ) -> UserToolConnection:
        if not ToolRegistry.exists(tool_name):
            raise ToolNotRegisteredError(tool_name)

        tool_class = ToolRegistry.get(tool_name)
        tool_instance = tool_class()

        if not tool_instance.validate_credentials(credentials):
            raise InvalidCredentialsError(tool_name)

        return await self.connection_repo.upsert(user_id, tool_name, credentials)

    async def disconnect_tool(self, user_id: UUID, tool_name: str) -> None:
        if not ToolRegistry.exists(tool_name):
            raise ToolNotRegisteredError(tool_name)
        await self.connection_repo.disconnect(user_id, tool_name)
