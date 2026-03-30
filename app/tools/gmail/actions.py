import base64
from contextvars import ContextVar
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from langchain_core.tools import tool

from app.tools.gmail.gmail_service import build_gmail_service_from_token, parse_message


_current_gmail_token: ContextVar[str | None] = ContextVar(
    "_current_gmail_token", default=None
)


def set_gmail_token(token_json: str) -> None:
    _current_gmail_token.set(token_json)


def _service():
    token_json = _current_gmail_token.get()
    if not token_json:
        raise ValueError("No Gmail token. Please connect Gmail first.")
    service, refreshed = build_gmail_service_from_token(token_json)
    if refreshed:
        _current_gmail_token.set(refreshed)
    return service


@tool
def get_inbox_status() -> dict:
    """Get Gmail inbox status: unread count and recent unread emails."""
    service = _service()

    result = (
        service.users()
        .messages()
        .list(userId="me", labelIds=["INBOX", "UNREAD"], maxResults=10)
        .execute()
    )
    unread_messages = result.get("messages", [])
    total_unread = result.get("resultSizeEstimate", 0)

    recent_unread = []
    for msg_ref in unread_messages[:5]:
        msg = (
            service.users()
            .messages()
            .get(userId="me", id=msg_ref["id"], format="full")
            .execute()
        )
        recent_unread.append(parse_message(msg))

    inbox_result = (
        service.users()
        .messages()
        .list(userId="me", labelIds=["INBOX"], maxResults=1)
        .execute()
    )

    return {
        "status": "success",
        "timestamp": datetime.utcnow().isoformat(),
        "summary": {
            "total_inbox": inbox_result.get("resultSizeEstimate", 0),
            "total_unread": total_unread,
            "recent_unread_count": len(recent_unread),
        },
        "recent_unread_emails": recent_unread,
    }


@tool
def list_emails(
    label: str = "INBOX",
    max_results: int = 10,
    unread_only: bool = False,
    query: str = "",
) -> dict:
    """List emails from a Gmail label/folder.

    Args:
        label: Gmail label (INBOX, SENT, SPAM, TRASH, STARRED, etc.)
        max_results: Number of emails to fetch (1-50)
        unread_only: If True, return only unread emails
        query: Gmail search query (e.g. 'from:boss@company.com subject:meeting')
    """
    service = _service()
    max_results = min(max_results, 50)

    label_ids = [label.upper()]
    if unread_only:
        label_ids.append("UNREAD")

    result = (
        service.users()
        .messages()
        .list(userId="me", labelIds=label_ids, maxResults=max_results, q=query)
        .execute()
    )

    emails = []
    for msg_ref in result.get("messages", []):
        msg = (
            service.users()
            .messages()
            .get(userId="me", id=msg_ref["id"], format="full")
            .execute()
        )
        emails.append(parse_message(msg))

    return {
        "status": "success",
        "label": label,
        "total_found": result.get("resultSizeEstimate", 0),
        "returned": len(emails),
        "emails": emails,
    }


@tool
def read_email(email_id: str) -> dict:
    """Read the full content of a specific email by its ID and mark it as read.

    Args:
        email_id: The Gmail message ID
    """
    service = _service()
    msg = (
        service.users()
        .messages()
        .get(userId="me", id=email_id, format="full")
        .execute()
    )
    service.users().messages().modify(
        userId="me", id=email_id, body={"removeLabelIds": ["UNREAD"]}
    ).execute()
    return {"status": "success", "email": parse_message(msg)}


@tool
def search_emails(query: str, max_results: int = 10) -> dict:
    """Search emails using Gmail search syntax.

    Args:
        query: Gmail search query (e.g. 'from:alice@example.com subject:invoice')
        max_results: Number of results to return
    """
    service = _service()
    max_results = min(max_results, 50)

    result = (
        service.users()
        .messages()
        .list(userId="me", q=query, maxResults=max_results)
        .execute()
    )

    emails = []
    for msg_ref in result.get("messages", []):
        msg = (
            service.users()
            .messages()
            .get(userId="me", id=msg_ref["id"], format="full")
            .execute()
        )
        emails.append(parse_message(msg))

    return {
        "status": "success",
        "query": query,
        "total_found": result.get("resultSizeEstimate", 0),
        "emails": emails,
    }


@tool
def send_email(to: str, subject: str, body: str, cc: str = "", bcc: str = "") -> dict:
    """Send an email via Gmail.

    Args:
        to: Recipient email address(es), comma-separated
        subject: Email subject line
        body: Email body (plain text)
        cc: CC email address(es), comma-separated
        bcc: BCC email address(es), comma-separated
    """
    service = _service()

    msg = MIMEMultipart()
    msg["To"] = to
    msg["Subject"] = subject
    if cc:
        msg["Cc"] = cc
    if bcc:
        msg["Bcc"] = bcc
    msg.attach(MIMEText(body, "plain"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")
    sent = service.users().messages().send(userId="me", body={"raw": raw}).execute()

    return {
        "status": "success",
        "message": f"Email sent to {to}",
        "message_id": sent["id"],
    }


@tool
def get_email_thread(thread_id: str) -> dict:
    """Get all messages in an email conversation thread.

    Args:
        thread_id: The Gmail thread ID
    """
    service = _service()
    thread = (
        service.users()
        .threads()
        .get(userId="me", id=thread_id, format="full")
        .execute()
    )
    messages = [parse_message(m) for m in thread.get("messages", [])]
    return {
        "status": "success",
        "thread_id": thread_id,
        "message_count": len(messages),
        "messages": messages,
    }


@tool
def mark_email(email_id: str, action: str) -> dict:
    """Mark an email as read, unread, starred, unstarred, or archived.

    Args:
        email_id: The Gmail message ID
        action: One of: 'read', 'unread', 'star', 'unstar', 'archive'
    """
    service = _service()

    action_map = {
        "read": (["UNREAD"], []),
        "unread": ([], ["UNREAD"]),
        "star": ([], ["STARRED"]),
        "unstar": (["STARRED"], []),
        "archive": (["INBOX"], []),
    }

    if action not in action_map:
        return {"status": "error", "message": f"Unknown action '{action}'."}

    remove_labels, add_labels = action_map[action]
    service.users().messages().modify(
        userId="me",
        id=email_id,
        body={"removeLabelIds": remove_labels, "addLabelIds": add_labels},
    ).execute()

    return {"status": "success", "message": f"Email {email_id} marked as {action}."}


@tool
def list_labels() -> dict:
    """List all Gmail labels and folders available in the mailbox."""
    service = _service()
    result = service.users().labels().list(userId="me").execute()
    labels = [
        {"id": lbl["id"], "name": lbl["name"], "type": lbl.get("type", "")}
        for lbl in result.get("labels", [])
    ]
    return {"status": "success", "labels": labels}
