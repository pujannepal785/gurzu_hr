from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_access_token
from app.db.documents import User
from app.db.repositories.tool_connection_repo import ToolConnectionRepo
from app.db.repositories.user_repo import UserRepo
from app.db.repositories.chat_repo import ChatRepo
from app.services.tool_service import ToolService
from app.services.user_service import UserService
from app.services.chat_service import ChatService

_bearer = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
) -> User:

    try:
        user_id = decode_access_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired."
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token."
        )

    user = await User.find_one(User.id == UUID(user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found."
        )

    return user


# ── Repositories ──────────────────────────────────────────────────────────────


def get_tool_connection_repo() -> ToolConnectionRepo:
    return ToolConnectionRepo()


def get_user_repo() -> UserRepo:
    return UserRepo()


def get_chat_repo() -> ChatRepo:
    return ChatRepo()


# ── Services ──────────────────────────────────────────────────────────────────


def get_tool_service(
    connection_repo: ToolConnectionRepo = Depends(get_tool_connection_repo),
) -> ToolService:
    return ToolService(connection_repo=connection_repo)


def get_user_service(
    user_repo: UserRepo = Depends(get_user_repo),
) -> UserService:
    return UserService(user_repo=user_repo)


def get_chat_service(
    connection_repo: ToolConnectionRepo = Depends(get_tool_connection_repo),
    chat_repo: ChatRepo = Depends(get_chat_repo),
    user_repo: UserRepo = Depends(get_user_repo),
) -> ChatService:
    return ChatService(
        connection_repo=connection_repo,
        chat_repo=chat_repo,
        user_repo=user_repo,
    )
