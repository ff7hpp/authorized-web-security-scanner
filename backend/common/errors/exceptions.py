"""Safe application-level API exceptions."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from rest_framework.exceptions import APIException

from .codes import ErrorCode


class APIError(APIException):
    """An intentional API error with stable code and safe structured details."""

    status_code = 400
    default_code = ErrorCode.BAD_REQUEST.value
    default_detail = "The request could not be processed."

    def __init__(
        self,
        detail: str | None = None,
        *,
        code: str | ErrorCode = ErrorCode.BAD_REQUEST,
        status_code: int | None = None,
        details: Mapping[str, Any] | None = None,
    ) -> None:
        self.error_code = str(code)
        self.error_details = dict(details or {})
        if status_code is not None:
            self.status_code = status_code
        super().__init__(detail=detail or self.default_detail, code=self.error_code)
