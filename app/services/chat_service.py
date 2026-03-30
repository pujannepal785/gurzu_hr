import json
from uuid import UUID
from typing import Any

import litellm

from app.registry.tool_registry import ToolRegistry
from app.db.repositories.tool_connection_repo import ToolConnectionRepo
from app.db.repositories.chat_repo import ChatRepo
from app.db.repositories.user_repo import UserRepo
from app.core.config import settings
from app.core.exceptions import ToolNotConnectedError, ToolNotRegisteredError


class ChatService:
    """
    Orchestrates a single chat turn:
      1. Persist user message
      2. Build LLM tool schemas from registry
      3. Call LiteLLM
      4. If tool call → guard check → execute → respond
      5. If plain response → return directly
      6. Persist assistant message
    """

    def __init__(
        self,
        connection_repo: ToolConnectionRepo,
        chat_repo: ChatRepo,
        user_repo: UserRepo,
    ):
        self.connection_repo = connection_repo
        self.chat_repo = chat_repo
        self.user_repo = user_repo

    async def handle_message(
        self,
        user_id: UUID,
        message: str,
        model: str | None = None,
    ) -> dict[str, Any]:
        # 1. Resolve model
        resolved_model = model or await self._get_user_model(user_id)

        # 2. Persist user message
        await self.chat_repo.save(user_id=user_id, role="user", content=message)

        # 3. Build tool schemas for LLM function calling
        llm_tools = self._build_llm_tools()

        # 4. Call LiteLLM
        response = await litellm.acompletion(
            model=resolved_model,
            messages=[{"role": "user", "content": message}],
            tools=llm_tools if llm_tools else None,
            tool_choice="auto" if llm_tools else None,
        )

        choice = response.choices[0]

        # 5a. Tool call path
        if choice.finish_reason == "tool_calls":
            return await self._handle_tool_call(
                user_id=user_id,
                tool_calls=choice.message.tool_calls,
                model=resolved_model,
            )

        # 5b. Plain response path
        content = choice.message.content
        await self.chat_repo.save(
            user_id=user_id,
            role="assistant",
            content=content,
            model_used=resolved_model,
        )
        return {"response": content, "model_used": resolved_model, "tool_used": None}

    # ── Private helpers ────────────────────────────────────────────────────────

    async def _handle_tool_call(
        self, user_id: UUID, tool_calls: list, model: str
    ) -> dict[str, Any]:
        tool_call = tool_calls[0]
        raw_name: str = tool_call.function.name  # "email__send_email"
        params: dict = json.loads(tool_call.function.arguments)

        tool_name, action = raw_name.split("__", 1)

        # Guard: tool registered?
        if not ToolRegistry.exists(tool_name):
            raise ToolNotRegisteredError(tool_name)

        # Guard: user connected?
        connection = await self.connection_repo.get(user_id, tool_name)
        if not connection:
            raise ToolNotConnectedError(tool_name)

        # Execute
        tool_instance = ToolRegistry.get(tool_name)()
        result = tool_instance.execute(action, params, connection.credentials)
        content = json.dumps(result) if isinstance(result, dict) else str(result)

        # Persist
        await self.chat_repo.save(
            user_id=user_id,
            role="assistant",
            content=content,
            model_used=model,
            tool_used=tool_name,
            tool_action=action,
            metadata={"params": params},
        )

        return {
            "response": content,
            "model_used": model,
            "tool_used": tool_name,
            "tool_action": action,
        }

    def _build_llm_tools(self) -> list[dict]:
        """
        Convert all registered tool actions into LiteLLM function-calling schema.
        Format: tool_name__action_name so we can split on __ to route the call.
        """
        tools = []
        for definition in ToolRegistry.all_definitions():
            for action in definition.actions:
                tools.append(
                    {
                        "type": "function",
                        "function": {
                            "name": f"{definition.name}__{action.name}",
                            "description": f"[{definition.display_name}] {action.description}",
                            "parameters": action.parameters,
                        },
                    }
                )
        return tools

    async def _get_user_model(self, user_id: UUID) -> str:
        model = await self.user_repo.get_preferred_model(user_id)
        return model or settings.DEFAULT_MODEL

    async def get_history(self, user_id: UUID, limit: int = 50) -> list:
        return await self.chat_repo.get_history(user_id=user_id, limit=limit)
