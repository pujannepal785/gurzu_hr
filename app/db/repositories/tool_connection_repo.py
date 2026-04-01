# from uuid import UUID
# from app.db.documents import UserToolConnection


# class ToolConnectionRepo:

#     async def get(self, user_id: UUID, tool_name: str) -> UserToolConnection | None:
#         return await UserToolConnection.find_one(
#             UserToolConnection.user_id == user_id,
#             UserToolConnection.tool_name == tool_name,
#             UserToolConnection.is_active == True,
#         )

#     async def get_all_for_user(self, user_id: UUID) -> list[UserToolConnection]:
#         return await UserToolConnection.find(
#             UserToolConnection.user_id == user_id,
#             UserToolConnection.is_active == True,
#         ).to_list()

#     async def upsert(
#         self, user_id: UUID, tool_name: str, credentials: dict
#     ) -> UserToolConnection:
#         existing = await self.get(user_id, tool_name)
#         if existing:
#             existing.credentials = credentials
#             existing.is_active = True
#             await existing.save()
#             return existing

#         connection = UserToolConnection(
#             user_id=user_id,
#             tool_name=tool_name,
#             credentials=credentials,
#         )
#         await connection.insert()
#         return connection

#     async def disconnect(self, user_id: UUID, tool_name: str) -> None:
#         connection = await self.get(user_id, tool_name)
#         if connection:
#             connection.is_active = False
#             await connection.save()
