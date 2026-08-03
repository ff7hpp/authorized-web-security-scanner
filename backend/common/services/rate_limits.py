"""Rate-limit interface without an enforcement backend."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class RateLimitDecision:
    """Result future endpoints can return from a rate-limit provider."""

    allowed: bool
    retry_after_seconds: int | None = None


class RateLimiter(Protocol):
    """Protocol for user, target, endpoint, and global rate-limit checks."""

    def check(self, key: str, *, limit: int, window_seconds: int) -> RateLimitDecision:
        """Evaluate one bounded operation key."""


class NoOpRateLimiter:
    """Explicit placeholder; it does not claim that production limits are active."""

    def check(self, key: str, *, limit: int, window_seconds: int) -> RateLimitDecision:
        return RateLimitDecision(allowed=True)
