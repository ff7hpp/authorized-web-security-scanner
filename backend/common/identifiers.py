"""Shared identifier and UTC timestamp conventions."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from django.utils import timezone


def new_uuid() -> UUID:
    """Return a new UUID for public resource identifiers."""

    return uuid4()


def parse_uuid(value: str | UUID) -> UUID:
    """Parse a UUID value and raise a predictable ValueError for invalid input."""

    if isinstance(value, UUID):
        return value
    return UUID(str(value))


def utc_now() -> datetime:
    """Return an aware UTC timestamp."""

    return timezone.now()


def isoformat_utc(value: datetime) -> str:
    """Serialize an aware timestamp using the API's UTC ISO-8601 form."""

    if timezone.is_naive(value):
        value = timezone.make_aware(value, UTC)
    return value.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
