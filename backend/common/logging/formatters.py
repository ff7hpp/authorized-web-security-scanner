"""JSON formatter with an allowlist of safe structured fields."""

from __future__ import annotations

import json
import logging
from typing import Any

from common.redaction import redact

from .context import get_request_id

SAFE_LOG_FIELDS = frozenset(
    {
        "duration_ms",
        "error_code",
        "event",
        "route",
        "scan_id",
        "status_code",
        "target_id",
        "task_id",
        "user_id",
    }
)


class JSONFormatter(logging.Formatter):
    """Serialize safe log fields as one JSON object per record."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "level": record.levelname,
            "logger": record.name,
            "message": redact(record.getMessage()),
            "timestamp": self.formatTime(record, self.datefmt),
        }
        request_id = get_request_id()
        if request_id:
            payload["request_id"] = request_id
        for field in SAFE_LOG_FIELDS:
            if hasattr(record, field):
                payload[field] = redact(getattr(record, field))
        if record.exc_info:
            payload["exception"] = redact(self.formatException(record.exc_info))
        return json.dumps(payload, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
