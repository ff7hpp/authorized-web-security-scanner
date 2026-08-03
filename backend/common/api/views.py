"""Base API view helpers shared by domain endpoints."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from common.errors.exceptions import APIError

from .responses import paginated_response, success_response


class BaseAPIView(APIView):
    """Provide consistent response and request-correlation helpers."""

    def success(
        self,
        data: Any,
        *,
        status: int = 200,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        return success_response(data, status=status, headers=headers)

    def paginated(
        self,
        data: Any,
        pagination: Mapping[str, Any],
        *,
        status: int = 200,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        return paginated_response(data, pagination, status=status, headers=headers)

    def raise_api_error(
        self,
        message: str,
        *,
        code: str,
        status: int = 400,
        details: Mapping[str, Any] | None = None,
    ) -> None:
        raise APIError(message, code=code, status_code=status, details=details)

    @property
    def request_id(self) -> str | None:
        request = self.request
        return getattr(request, "request_id", None)


class BaseGenericAPIView(GenericAPIView[Any]):
    """GenericAPIView equivalent for paginated domain list endpoints."""

    def success(
        self,
        data: Any,
        *,
        status: int = 200,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        return success_response(data, status=status, headers=headers)

    def paginated(
        self,
        data: Any,
        pagination: Mapping[str, Any],
        *,
        status: int = 200,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        return paginated_response(data, pagination, status=status, headers=headers)

    @property
    def request_id(self) -> str | None:
        request = self.request
        return getattr(request, "request_id", None)
