"""Global DRF exception normalization with safe public diagnostics."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

from rest_framework.exceptions import APIException, ErrorDetail, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from common.identifiers import new_uuid
from common.redaction import redact, sanitize_log_string

from .codes import ErrorCode

logger = logging.getLogger(__name__)


def _request_id(request: Any) -> str:
    request_id = getattr(request, "request_id", None)
    return str(request_id) if request_id else str(new_uuid())


def _default_code(status_code: int) -> str:
    return {
        400: ErrorCode.BAD_REQUEST.value,
        401: ErrorCode.AUTHENTICATION_REQUIRED.value,
        403: ErrorCode.PERMISSION_DENIED.value,
        404: ErrorCode.NOT_FOUND.value,
        405: ErrorCode.METHOD_NOT_ALLOWED.value,
        409: ErrorCode.CONFLICT.value,
        412: ErrorCode.PRECONDITION_FAILED.value,
        415: ErrorCode.UNSUPPORTED_MEDIA_TYPE.value,
        429: ErrorCode.RATE_LIMIT_EXCEEDED.value,
        503: ErrorCode.SERVICE_UNAVAILABLE.value,
    }.get(status_code, ErrorCode.INTERNAL_ERROR.value)


def _default_message(status_code: int) -> str:
    return {
        400: "The request could not be processed.",
        401: "Authentication is required.",
        403: "You do not have permission to perform this action.",
        404: "The requested resource was not found.",
        405: "This method is not allowed.",
        409: "The request conflicts with the current resource state.",
        412: "The request precondition was not satisfied.",
        415: "The request content type is not supported.",
        429: "Too many requests. Try again later.",
        503: "The service is temporarily unavailable.",
    }.get(status_code, "An unexpected error occurred.")


def _normalize_details(value: Any) -> Any:
    if isinstance(value, ErrorDetail):
        return {"code": str(value.code), "message": sanitize_log_string(str(value))}
    if isinstance(value, Mapping):
        return {str(key): _normalize_details(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_normalize_details(item) for item in value]
    return redact(value)


def exception_handler(exc: Exception, context: dict[str, Any]) -> Response:
    """Return the documented error envelope for expected and unexpected failures."""

    request = context.get("request")
    request_id = _request_id(request)
    response = drf_exception_handler(exc, context)

    if response is None:
        logger.exception(
            "Unhandled API exception",
            extra={"request_id": request_id, "error_code": ErrorCode.INTERNAL_ERROR.value},
        )
        return Response(
            {
                "error": {
                    "code": ErrorCode.INTERNAL_ERROR.value,
                    "message": _default_message(500),
                    "details": {},
                    "request_id": request_id,
                }
            },
            status=500,
        )

    status_code = response.status_code
    code = getattr(exc, "error_code", None) or (
        ErrorCode.VALIDATION_ERROR.value
        if isinstance(exc, ValidationError)
        else _default_code(status_code)
    )
    if isinstance(exc, APIException) and isinstance(exc.detail, str):
        message = sanitize_log_string(str(exc.detail))
    else:
        message = (
            "One or more fields are invalid."
            if status_code == 400
            else _default_message(status_code)
        )
    details = getattr(exc, "error_details", None)
    if details is None:
        details = _normalize_details(response.data) if status_code == 400 else {}

    return Response(
        {
            "error": {
                "code": str(code),
                "message": message,
                "details": details,
                "request_id": request_id,
            }
        },
        status=status_code,
        headers=getattr(response, "headers", None),
    )
