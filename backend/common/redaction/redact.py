"""Defensive redaction for sensitive values and untrusted log text."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

REDACTED = "[REDACTED]"
MAX_LOG_STRING_LENGTH = 1_000
SENSITIVE_KEY_PARTS = frozenset(
    {
        "access_token",
        "api_key",
        "authorization",
        "cookie",
        "database_url",
        "password",
        "private_key",
        "refresh_token",
        "redis_url",
        "secret",
        "storage_credentials",
        "token",
        "verification_token",
    }
)
SENSITIVE_VALUE_PATTERNS = (
    re.compile(r"(?i)(bearer\s+)[^\s,;]+"),
    re.compile(r"(?i)(basic\s+)[^\s,;]+"),
    re.compile(r"(?i)([?&](?:access_token|api_key|password|refresh_token|secret|token)=)[^&\s]+"),
)


def _is_sensitive_key(key: object) -> bool:
    normalized = str(key).strip().lower().replace("-", "_")
    return any(part in normalized.split("_") or part == normalized for part in SENSITIVE_KEY_PARTS)


def sanitize_log_string(value: str, *, max_length: int = MAX_LOG_STRING_LENGTH) -> str:
    """Bound and neutralize control characters before structured serialization."""

    sanitized = "".join(char if char.isprintable() or char in " \t" else "?" for char in value)
    sanitized = sanitized[:max_length]
    for pattern in SENSITIVE_VALUE_PATTERNS:
        sanitized = pattern.sub(r"\1" + REDACTED, sanitized)
    return sanitized


def redact(value: Any, *, max_length: int = MAX_LOG_STRING_LENGTH) -> Any:
    """Recursively redact sensitive mapping values and sanitize strings."""

    if isinstance(value, str):
        return sanitize_log_string(value, max_length=max_length)
    if isinstance(value, Mapping):
        return redact_mapping(value, max_length=max_length)
    if isinstance(value, Sequence) and not isinstance(value, (bytes, bytearray)):
        return [redact(item, max_length=max_length) for item in value]
    if isinstance(value, (bytes, bytearray)):
        return REDACTED
    return value


def redact_mapping(
    value: Mapping[object, Any], *, max_length: int = MAX_LOG_STRING_LENGTH
) -> dict[str, Any]:
    """Return a JSON-friendly mapping with sensitive keys removed from diagnostics."""

    return {
        str(key): REDACTED if _is_sensitive_key(key) else redact(item, max_length=max_length)
        for key, item in value.items()
    }
