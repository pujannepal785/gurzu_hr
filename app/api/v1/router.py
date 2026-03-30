from fastapi import APIRouter
from app.api.v1 import auth, tools, chat, models

router = APIRouter()
router.include_router(auth.router)
router.include_router(tools.router)
router.include_router(chat.router)
router.include_router(models.router)
