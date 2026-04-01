# import json
# from uuid import UUID
# from typing import Any

# import litellm

# from app.registry.tool_registry import ToolRegistry
# from app.db.repositories.tool_connection_repo import ToolConnectionRepo
# from app.db.repositories.chat_repo import ChatRepo
# from app.db.repositories.user_repo import UserRepo
# from app.core.config import settings
# from app.core.exceptions import ToolNotConnectedError, ToolNotRegisteredError


# class ChatService:
#     """
#     Orchestrates a single chat turn:
#       1. Persist user message
#       2. Build LLM tool schemas from registry
#       3. Call LiteLLM
#       4. If tool call → guard check → execute → respond
#       5. If plain response → return directly
#       6. Persist assistant message
#     """

#     def __init__(
#         self,
#         connection_repo: ToolConnectionRepo,
#         chat_repo: ChatRepo,
#         user_repo: UserRepo,
#     ):
#         self.connection_repo = connection_repo
#         self.chat_repo = chat_repo
#         self.user_repo = user_repo

#     async def handle_message(
#         self,
#         user_id: UUID,
#         message: str,
#         model: str | None = None,
#     ) -> dict[str, Any]:
#         # 1. Resolve model
#         resolved_model = model or await self._get_user_model(user_id)

#         # 2. Persist user message
#         await self.chat_repo.save(user_id=user_id, role="user", content=message)

#         # 3. Build tool schemas for LLM function calling
#         llm_tools = self._build_llm_tools()

#         # 4. Call LiteLLM
#         response = await litellm.acompletion(
#             model=resolved_model,
#             messages=[{"role": "user", "content": message}],
#             tools=llm_tools if llm_tools else None,
#             tool_choice="auto" if llm_tools else None,
#         )

#         choice = response.choices[0]

#         # 5a. Tool call path
#         if choice.finish_reason == "tool_calls":
#             return await self._handle_tool_call(
#                 user_id=user_id,
#                 tool_calls=choice.message.tool_calls,
#                 model=resolved_model,
#             )

#         # 5b. Plain response path
#         content = choice.message.content
#         await self.chat_repo.save(
#             user_id=user_id,
#             role="assistant",
#             content=content,
#             model_used=resolved_model,
#         )
#         return {"response": content, "model_used": resolved_model, "tool_used": None}

#     # ── Private helpers ────────────────────────────────────────────────────────

#     async def _handle_tool_call(
#         self, user_id: UUID, tool_calls: list, model: str
#     ) -> dict[str, Any]:
#         tool_call = tool_calls[0]
#         raw_name: str = tool_call.function.name  # "email__send_email"
#         params: dict = json.loads(tool_call.function.arguments)

#         tool_name, action = raw_name.split("__", 1)

#         # Guard: tool registered?
#         if not ToolRegistry.exists(tool_name):
#             raise ToolNotRegisteredError(tool_name)

#         # Guard: user connected?
#         connection = await self.connection_repo.get(user_id, tool_name)
#         if not connection:
#             raise ToolNotConnectedError(tool_name)

#         # Execute
#         tool_instance = ToolRegistry.get(tool_name)()
#         result = tool_instance.execute(action, params, connection.credentials)
#         content = json.dumps(result) if isinstance(result, dict) else str(result)

#         # Persist
#         await self.chat_repo.save(
#             user_id=user_id,
#             role="assistant",
#             content=content,
#             model_used=model,
#             tool_used=tool_name,
#             tool_action=action,
#             metadata={"params": params},
#         )

#         return {
#             "response": content,
#             "model_used": model,
#             "tool_used": tool_name,
#             "tool_action": action,
#         }

#     def _build_llm_tools(self) -> list[dict]:
#         """
#         Convert all registered tool actions into LiteLLM function-calling schema.
#         Format: tool_name__action_name so we can split on __ to route the call.
#         """
#         tools = []
#         for definition in ToolRegistry.all_definitions():
#             for action in definition.actions:
#                 tools.append(
#                     {
#                         "type": "function",
#                         "function": {
#                             "name": f"{definition.name}__{action.name}",
#                             "description": f"[{definition.display_name}] {action.description}",
#                             "parameters": action.parameters,
#                         },
#                     }
#                 )
#         return tools

#     async def _get_user_model(self, user_id: UUID) -> str:
#         model = await self.user_repo.get_preferred_model(user_id)
#         return model or settings.DEFAULT_MODEL

#     async def get_history(self, user_id: UUID, limit: int = 50) -> list:
#         return await self.chat_repo.get_history(user_id=user_id, limit=limit)


# ── LangGraph Chat Agent (Gmail) ───────────────────────────────────────────────

from contextvars import ContextVar  # still needed for _current_user_email
from typing import TypedDict, Annotated

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.messages import trim_messages as trim_msgs
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.message import add_messages
from loguru import logger

from app.db.documents import GmailUser
from app.tools.gmail.actions import (
    get_inbox_status,
    list_emails,
    read_email,
    search_emails,
    send_email,
    get_email_thread,
    list_labels,
    mark_email,
    _current_gmail_token,  # shared ContextVar — must be the same object tools read
)

_current_user_email: ContextVar[str | None] = ContextVar(
    "_current_user_email", default=None
)


def trim_messages_reducer(
    existing: list[HumanMessage | AIMessage], new: list[HumanMessage | AIMessage]
) -> list[HumanMessage | AIMessage]:
    """Add messages (with deduplication) and automatically trim."""
    merged = add_messages(existing, new)
    return trim_msgs(
        merged,
        strategy="last",
        token_counter=len,
        max_tokens=35,
        start_on="human",
        include_system=True,
    )


class AgentState(TypedDict):
    messages: Annotated[list[HumanMessage | AIMessage], trim_messages_reducer]


SYSTEM_PROMPT = """You are a helpful Gmail assistant with access to the user's Gmail account.
You can help with:
- Checking inbox status and unread email counts
- Listing, reading, and searching emails
- Sending emails
- Managing labels and organizing mail
- Reading full email threads

When the user asks about their "mail status" or "current emails", use get_inbox_status first
to give them a concise summary. Always be clear, helpful, and concise in your responses.
Format email summaries nicely — show sender, subject, date, and a brief snippet.
Never expose internal IDs unless the user explicitly asks for them.
If the normal greetings are there just greet the user and ask how you can help with their mail today.
"""


class ChatAgent:
    TOOLS = [
        get_inbox_status,
        list_emails,
        read_email,
        search_emails,
        send_email,
        get_email_thread,
        list_labels,
        mark_email,
    ]

    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.checkpoint = MemorySaver()
        self.graph = self._build_graph()

    def _build_graph(self):
        llm_with_tools = self.llm.bind_tools(self.TOOLS)

        async def agent_node(state: dict):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
            logger.debug(f"Agent received messages: {messages}")
            response = await llm_with_tools.ainvoke(messages)
            return {"messages": [response]}

        def should_continue(state: dict) -> str:
            last = state["messages"][-1]
            if hasattr(last, "tool_calls") and last.tool_calls:
                return "tools"
            return END

        builder = StateGraph(AgentState)
        builder.add_node("agent", agent_node)
        builder.add_node("tools", ToolNode(self.TOOLS))
        builder.set_entry_point("agent")
        builder.add_conditional_edges(
            "agent", should_continue, {"tools": "tools", END: END}
        )
        return builder.compile(checkpointer=self.checkpoint)

    async def invoke(self, message: str, email: str | None = None):
        if email:
            user = await GmailUser.find_one(GmailUser.email == email)
            if not user:
                return "Gmail not connected. Please connect your account first."
            tok1 = _current_gmail_token.set(user.gmail_token)
            tok2 = _current_user_email.set(email)
            config = {"configurable": {"thread_id": email or "default"}}
            try:
                result = await self.graph.ainvoke(
                    {"messages": [HumanMessage(content=message)]}, config=config
                )
                refreshed = _current_gmail_token.get()
                if refreshed != user.gmail_token and email:
                    await GmailUser.find_one(GmailUser.email == email).update(
                        {"$set": {"gmail_token": refreshed}}
                    )
                return result["messages"][-1].content
            finally:
                _current_gmail_token.reset(tok1)
                _current_user_email.reset(tok2)
