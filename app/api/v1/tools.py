from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.services.tool_service import ToolService
from app.core.dependencies import get_tool_service
from app.core.exceptions import (
    ToolNotRegisteredError,
    InvalidCredentialsError,
)

router = APIRouter(prefix="/tools", tags=["Tools"])


class ConnectToolRequest(BaseModel):
    credentials: dict


@router.get("/")
async def list_all_tools(svc: ToolService = Depends(get_tool_service)):
    """All tools available in the system (from the plugin registry)."""
    return svc.get_all_tools()


@router.get("/connected")
async def list_connected_tools(
    user_id: UUID,
    svc: ToolService = Depends(get_tool_service),
):
    """Tools the current user has connected."""
    return await svc.get_connected_tools(user_id)


@router.post("/{tool_name}/connect")
async def connect_tool(
    tool_name: str,
    body: ConnectToolRequest,
    user_id: UUID,
    svc: ToolService = Depends(get_tool_service),
):
    try:
        connection = await svc.connect_tool(user_id, tool_name, body.credentials)
        return {"message": f"Connected to {tool_name}.", "connection_id": str(connection.id)}
    except ToolNotRegisteredError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except InvalidCredentialsError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.delete("/{tool_name}/disconnect")
async def disconnect_tool(
    tool_name: str,
    user_id: UUID,
    svc: ToolService = Depends(get_tool_service),
):
    try:
        await svc.disconnect_tool(user_id, tool_name)
        return {"message": f"Disconnected from {tool_name}."}
    except ToolNotRegisteredError as e:
        raise HTTPException(status_code=404, detail=str(e))
