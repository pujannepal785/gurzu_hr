from fastapi import APIRouter
from app.api.v1 import auth, chat, gmail
# from app.api.v1 import tools   # needs UserToolConnection + tool_service
# from app.api.v1 import models  # needs user_service

router = APIRouter()
router.include_router(auth.router)
router.include_router(chat.router)
router.include_router(gmail.router)
# router.include_router(tools.router)
# router.include_router(models.router)
