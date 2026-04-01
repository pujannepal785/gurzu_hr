from datetime import datetime, timezone


def ensure_aware_utc(value: datetime) -> datetime:
    """Return a timezone-aware datetime in UTC.

    Mongo can return naive datetimes depending on driver settings.
    """
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
