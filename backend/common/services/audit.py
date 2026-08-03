"""Audit-service interface without persistence or domain behavior."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(frozen=True, slots=True)
class AuditEvent:
    """Safe event data passed to a future audit app implementation."""

    action: str
    outcome: str
    actor_id: str | None = None
    resource_id: str | None = None
    request_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class AuditRecorder(Protocol):
    """Protocol for centralized append-only audit recording."""

    def record(self, event: AuditEvent) -> None:
        """Record one already-sanitized audit event."""


class NoOpAuditRecorder:
    """Explicit placeholder until Phase 4 adds the audit app and storage."""

    def record(self, event: AuditEvent) -> None:
        return None
