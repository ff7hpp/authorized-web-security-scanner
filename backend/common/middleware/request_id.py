"""Generate and propagate safe request identifiers."""

from __future__ import annotations

from collections.abc import Callable
from uuid import UUID

from django.http import HttpRequest, HttpResponseBase

from common.identifiers import new_uuid
from common.logging.context import reset_request_id, set_request_id

REQUEST_ID_HEADER = "X-Request-ID"


def normalize_request_id(value: str | None) -> str:
    """Accept only canonicalizable UUID values; replace everything else."""

    if value and len(value) <= 64:
        try:
            return str(UUID(value))
        except ValueError:
            pass
    return str(new_uuid())


class RequestIDMiddleware:
    """Attach one request ID to request state, logs, errors, and response headers."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponseBase]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponseBase:
        request_id = normalize_request_id(request.headers.get(REQUEST_ID_HEADER))
        request.request_id = request_id  # type: ignore[attr-defined]
        token = set_request_id(request_id)
        try:
            response = self.get_response(request)
            response[REQUEST_ID_HEADER] = request_id
            return response
        finally:
            reset_request_id(token)
