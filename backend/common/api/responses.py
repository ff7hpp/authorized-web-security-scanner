"""Standard DRF success response envelopes."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from rest_framework.response import Response


def success_response(
    data: Any,
    *,
    status: int = 200,
    headers: Mapping[str, str] | None = None,
) -> Response:
    """Return a single-resource or accepted-operation response."""

    return Response({"data": data}, status=status, headers=headers)


def paginated_response(
    data: Any,
    pagination: Mapping[str, Any],
    *,
    status: int = 200,
    headers: Mapping[str, str] | None = None,
) -> Response:
    """Return the versioned collection response envelope."""

    return Response({"data": data, "pagination": dict(pagination)}, status=status, headers=headers)
