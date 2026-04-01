class ToolNotRegisteredError(Exception):
    """Raised when a tool slug is not found in the registry."""
    def __init__(self, tool_name: str):
        super().__init__(f"Tool '{tool_name}' is not registered.")
        self.tool_name = tool_name


class ToolNotConnectedError(Exception):
    """Raised when a user tries to use a tool they haven't connected."""
    def __init__(self, tool_name: str):
        super().__init__(f"You are not connected to '{tool_name}'. Connect it from your dashboard.")
        self.tool_name = tool_name


class InvalidCredentialsError(Exception):
    """Raised when tool credentials fail validation."""
    def __init__(self, tool_name: str):
        super().__init__(f"Invalid credentials for tool '{tool_name}'.")
        self.tool_name = tool_name


class InvalidModelError(Exception):
    """Raised when a model ID is not in the available models list."""
    def __init__(self, model_id: str):
        super().__init__(f"Model '{model_id}' is not available.")
        self.model_id = model_id
