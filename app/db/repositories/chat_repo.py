# from uuid import UUID
# from app.db.documents import ChatMessage


# class ChatRepo:

#     async def save(
#         self,
#         user_id: UUID,
#         role: str,
#         content: str,
#         model_used: str | None = None,
#         tool_used: str | None = None,
#         tool_action: str | None = None,
#         metadata: dict | None = None,
#     ) -> ChatMessage:
#         msg = ChatMessage(
#             user_id=user_id,
#             role=role,
#             content=content,
#             model_used=model_used,
#             tool_used=tool_used,
#             tool_action=tool_action,
#             metadata=metadata or {},
#         )
#         await msg.insert()
#         return msg

#     async def get_history(
#         self, user_id: UUID, limit: int = 50
#     ) -> list[ChatMessage]:
#         return (
#             await ChatMessage.find(ChatMessage.user_id == user_id)
#             .sort(-ChatMessage.created_at)
#             .limit(limit)
#             .to_list()
#         )
