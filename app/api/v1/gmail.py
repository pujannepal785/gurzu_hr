from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse, JSONResponse
from google_auth_oauthlib.flow import Flow

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.db.documents import User
from app.tools.gmail.gmail_service import SCOPES  # single source of truth

REDIRECT_URI = "http://localhost:8000/api/v1/auth/gmail/callback"

router = APIRouter(prefix="/auth/gmail", tags=["gmail-auth"])

# Pending flows keyed by user_id (str) — survives between /connect and /callback
_pending_flows: dict[str, Flow] = {}


@router.get("/connect")
async def gmail_connect(user: User = Depends(get_current_user)):
    """Return the Google OAuth2 authorization URL — frontend redirects to it."""
    credentials_path = settings.GMAIL_CREDENTIALS_PATH
    if not Path(credentials_path).exists():
        return JSONResponse(
            status_code=400,
            content={
                "error": "credentials.json not found. Download it from Google Cloud Console."
            },
        )

    flow = Flow.from_client_secrets_file(
        credentials_path, scopes=SCOPES, redirect_uri=REDIRECT_URI
    )
    authorization_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        state=str(user.id),
    )

    _pending_flows[str(user.id)] = flow
    return {"authorization_url": authorization_url}


@router.get("/callback")
async def gmail_callback(request: Request):
    """Handle OAuth2 callback — save Gmail token to user's account."""
    code = request.query_params.get("code")
    user_id = request.query_params.get("state")

    if not code or not user_id:
        return JSONResponse(
            status_code=400,
            content={"error": "Missing authorization code or user state."},
        )

    flow = _pending_flows.pop(user_id, None)
    if flow is None:
        return JSONResponse(
            status_code=400,
            content={"error": "OAuth session expired. Please try connecting again."},
        )

    flow.fetch_token(code=code)
    creds = flow.credentials

    from bson import ObjectId
    user = await User.find_one({"_id": ObjectId(user_id)})
    if not user:
        return JSONResponse(status_code=400, content={"error": "User not found."})

    user.gmail_token = creds.to_json()
    user.gmail_connected_at = datetime.now(timezone.utc)
    user.updated_at = datetime.now(timezone.utc)
    await user.save()

    return RedirectResponse(url="http://localhost:5173/dashboard")


@router.get("/status")
async def gmail_status(user: User = Depends(get_current_user)):
    """Check if Gmail is connected for current user."""
    return {
        "connected": user.gmail_token is not None,
        "email": user.email,
        "gmail_connected_at": user.gmail_connected_at,
    }


@router.get("/disconnect")
async def gmail_disconnect(user: User = Depends(get_current_user)):
    """Disconnect Gmail by removing token from user account."""
    user.gmail_token = None
    user.gmail_connected_at = None
    user.updated_at = datetime.now(timezone.utc)
    await user.save()
    return {"status": "disconnected"}
