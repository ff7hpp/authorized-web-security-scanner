"""Small DRF test helpers that assert public API contracts."""

from __future__ import annotations

from typing import Any, cast

from rest_framework.test import APIClient


def api_client() -> APIClient:
    return APIClient()


def assert_success_response(response: Any, *, status_code: int = 200) -> Any:
    assert response.status_code == status_code
    body = cast(dict[str, Any], response.json())
    assert set(body) == {"data"}
    return body["data"]


def assert_error_response(response: Any, *, code: str, status_code: int) -> dict[str, Any]:
    assert response.status_code == status_code
    body = cast(dict[str, Any], response.json())
    error = cast(dict[str, Any], body["error"])
    assert error["code"] == code
    assert set(error) == {"code", "message", "details", "request_id"}
    return error
