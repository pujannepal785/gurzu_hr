from typing import Type
from app.tools.base import BaseTool, ToolDefinition


class ToolRegistry:
    """
    Central plugin registry for all tools.

    Tools self-register via the @ToolRegistry.register decorator.
    Core business logic depends ONLY on this registry — never on concrete tool classes.

    Usage:
        @ToolRegistry.register
        class MyTool(BaseTool):
            ...
    """

    _tools: dict[str, Type[BaseTool]] = {}

    @classmethod
    def register(cls, tool_class: Type[BaseTool]) -> Type[BaseTool]:
        """
        Class decorator. Registers tool_class under its definition name.
        Called automatically on module import via tools/loader.py autodiscovery.
        """
        definition = tool_class.definition()
        if definition.name in cls._tools:
            raise ValueError(
                f"Tool '{definition.name}' is already registered. "
                f"Each tool must have a unique name."
            )
        cls._tools[definition.name] = tool_class
        return tool_class

    @classmethod
    def get(cls, name: str) -> Type[BaseTool]:
        """Retrieve a tool class by its slug name. Raises KeyError if not found."""
        if name not in cls._tools:
            raise KeyError(f"Tool '{name}' is not registered.")
        return cls._tools[name]

    @classmethod
    def all_definitions(cls) -> list[ToolDefinition]:
        """Return metadata for all registered tools (used by dashboard + LLM)."""
        return [tool_class.definition() for tool_class in cls._tools.values()]

    @classmethod
    def exists(cls, name: str) -> bool:
        return name in cls._tools

    @classmethod
    def registered_names(cls) -> list[str]:
        return list(cls._tools.keys())
