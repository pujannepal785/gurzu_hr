# from uuid import UUID
# from app.db.documents import User


# class UserRepo:

#     async def get(self, user_id: UUID) -> User | None:
#         return await User.find_one(User.id == user_id)

#     async def get_by_email(self, email: str) -> User | None:
#         return await User.find_one(User.email == email)

#     async def create(self, email: str) -> User:
#         user = User(email=email)
#         await user.insert()
#         return user

#     async def get_preferred_model(self, user_id: UUID) -> str | None:
#         user = await self.get(user_id)
#         return user.preferred_model if user else None

#     async def set_preferred_model(self, user_id: UUID, model_id: str) -> None:
#         user = await self.get(user_id)
#         if not user:
#             raise ValueError(f"User '{user_id}' not found.")
#         user.preferred_model = model_id
#         await user.save()
