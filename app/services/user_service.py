# from uuid import UUID
# from app.db.repositories.user_repo import UserRepo
# from app.db.documents import User
# from app.core.config import settings
# from app.core.exceptions import InvalidModelError


# class UserService:
#     def __init__(self, user_repo: UserRepo):
#         self.user_repo = user_repo

#     async def get_or_create(self, email: str) -> User:
#         user = await self.user_repo.get_by_email(email)
#         if not user:
#             user = await self.user_repo.create(email)
#         return user

#     async def set_preferred_model(self, user_id: UUID, model_id: str) -> None:
#         valid_ids = {m.id for m in settings.AVAILABLE_MODELS}
#         if model_id not in valid_ids:
#             raise InvalidModelError(model_id)
#         await self.user_repo.set_preferred_model(user_id, model_id)

#     async def get_preferred_model(self, user_id: UUID) -> str:
#         model = await self.user_repo.get_preferred_model(user_id)
#         return model or settings.DEFAULT_MODEL
