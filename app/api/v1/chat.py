from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.dependencies import get_current_user
from app.db.documents import User

router = APIRouter(prefix="/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    message: str
    # model_id: str | None = None


# @router.post("/")
# async def chat(
#     req: ChatRequest,
#     user: User = Depends(get_current_user),
#     svc: ChatService = Depends(get_chat_service),
# ):
#     try:
#         result = await svc.handle_message(
#             user_id=user.id,
#             message=req.message,
#             model=req.model_id,
#         )
#         return result
#     except ToolNotConnectedError as e:
#         return {"response": str(e), "tool_used": None, "model_used": None}
#     except ToolNotRegisteredError as e:
#         raise HTTPException(status_code=404, detail=str(e))


# @router.get("/history")
# async def chat_history(
#     limit: int = 50,
#     user: User = Depends(get_current_user),
#     svc: ChatService = Depends(get_chat_service),
# ):
#     return await svc.get_history(user_id=user.id, limit=limit)


from app.services.chat_service import ChatAgent
from langchain_openai import ChatOpenAI
from app.core.config import settings

llm = ChatOpenAI(model=settings.OPENAI_MODEL, api_key=settings.OPENAI_KEY)


agent = ChatAgent(llm=llm)


@router.post("/")
async def chat_mail(
    request: ChatRequest,
    user: User = Depends(get_current_user),
):
    response = await agent.invoke(
        message=request.message,
        email=user.email,
    )
    return {"response": response}
