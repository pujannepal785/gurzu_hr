import base64
import json

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
]


def build_gmail_service_from_token(token_json: str):
    """
    Build Gmail API service from a stored OAuth2 token JSON string.
    Returns (service, new_token_json | None).
    new_token_json is set if the token was refreshed — caller must persist it.
    """
    info = json.loads(token_json)
    creds = Credentials.from_authorized_user_info(info, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            return build("gmail", "v1", credentials=creds), creds.to_json()
        raise ValueError(
            "Gmail token expired and cannot be refreshed. Re-authenticate."
        )

    return build("gmail", "v1", credentials=creds), None


def parse_message(msg: dict) -> dict:
    """Parse a raw Gmail API message into a clean dict."""
    headers = {h["name"]: h["value"] for h in msg["payload"].get("headers", [])}

    body = ""
    payload = msg["payload"]
    if "parts" in payload:
        for part in payload["parts"]:
            if part["mimeType"] == "text/plain" and "data" in part.get("body", {}):
                body = base64.urlsafe_b64decode(part["body"]["data"]).decode(
                    "utf-8", errors="replace"
                )
                break
    elif "data" in payload.get("body", {}):
        body = base64.urlsafe_b64decode(payload["body"]["data"]).decode(
            "utf-8", errors="replace"
        )

    return {
        "id": msg["id"],
        "thread_id": msg.get("threadId", ""),
        "subject": headers.get("Subject", "(no subject)"),
        "from": headers.get("From", ""),
        "to": headers.get("To", ""),
        "date": headers.get("Date", ""),
        "snippet": msg.get("snippet", ""),
        "body": body[:2000],
        "labels": msg.get("labelIds", []),
        "is_unread": "UNREAD" in msg.get("labelIds", []),
    }
