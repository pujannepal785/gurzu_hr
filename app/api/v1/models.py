from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.services.user_service import UserService
from app.core.dependencies import get_user_service
from app.core.config import settings
from app.core.exceptions import InvalidModelError

router = APIRouter(prefix="/models", tags=["Models"])


class SetModelRequest(BaseModel):
    model_id: str


@router.get("/")
async def list_models():
    """All LLM models available for the dropdown."""
    return settings.AVAILABLE_MODELS


@router.put("/preference")
async def set_preferred_model(
    user_id: UUID,
    body: SetModelRequest,
    svc: UserService = Depends(get_user_service),
):
    try:
        await svc.set_preferred_model(user_id, body.model_id)
        return {"message": f"Preferred model set to '{body.model_id}'."}
    except InvalidModelError as e:
        raise HTTPException(status_code=400, detail=str(e))
