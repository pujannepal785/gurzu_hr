from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.dependencies import get_chat_service, get_current_user
from app.db.documents import User
from app.services.chat_service import ChatService
from app.core.exceptions import ToolNotConnectedError, ToolNotRegisteredError

router = APIRouter(prefix="/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    message: str
    model_id: str | None = None   # overrides user preference if provided


@router.post("/")
async def chat(
    req: ChatRequest,
    user: User = Depends(get_current_user),       # ← gets user from JWT
    svc: ChatService = Depends(get_chat_service),
):
    try:
        result = await svc.handle_message(
            user_id=user.id,
            message=req.message,
            model=req.model_id,
        )
        return result
    except ToolNotConnectedError as e:
        return {"response": str(e), "tool_used": None, "model_used": None}
    except ToolNotRegisteredError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/history")
async def chat_history(
    limit: int = 50,
    user: User = Depends(get_current_user),
    svc: ChatService = Depends(get_chat_service),
):
    return await svc.get_history(user_id=user.id, limit=limit)


#From here you have to implement 
# @router.post("/chat")
# async def chat_mail(
#     request: ChatRequest,
#     session_id:uuid.UUID,
#     user:Depends(get_current_user)
# ):
    