from pymongo import AsyncMongoClient
from beanie import init_beanie
from app.core.config import settings
from app.db.documents import User, UserToolConnection, ChatMessage


async def init_db() -> None:
    client = AsyncMongoClient(settings.MONGO_URI)
    await init_beanie(
        database=client[settings.MONGO_DB_NAME],
        document_models=[User, UserToolConnection, ChatMessage],
    )
