from __future__ import annotations

import json
import logging
from uuid import UUID

import pytest
from django.http import HttpRequest, JsonResponse
from django.test import RequestFactory, override_settings
from django.urls import path
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.test import APIClient
from rest_framework.views import APIView

from common.api.responses import success_response
from common.errors.codes import ErrorCode
from common.errors.exceptions import APIError
from common.logging.context import get_request_id, set_request_id
from common.logging.formatters import JSONFormatter
from common.middleware.request_id import (
    REQUEST_ID_HEADER,
    RequestIDMiddleware,
    normalize_request_id,
)


class ConflictView(APIView):
    permission_classes = [AllowAny]

    def get(self, request: object) -> object:
        raise APIError(
            "The target is not ready.",
            code=ErrorCode.CONFLICT,
            status_code=status.HTTP_409_CONFLICT,
            details={"state": "pending"},
        )


class BrokenView(APIView):
    permission_classes = [AllowAny]

    def get(self, request: object) -> object:
        raise RuntimeError("database password should never reach clients")


class ValidationView(APIView):
    permission_classes = [AllowAny]

    def get(self, request: object) -> object:
        raise ValidationError({"email": ["Enter a valid email address."]})


urlpatterns = [
    path("conflict/", ConflictView.as_view()),
    path("broken/", BrokenView.as_view()),
    path("validation/", ValidationView.as_view()),
]


def test_success_response_uses_data_envelope() -> None:
    response = success_response({"id": "resource"}, status=status.HTTP_201_CREATED)

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data == {"data": {"id": "resource"}}


def test_request_id_accepts_uuid_and_replaces_invalid_values() -> None:
    supplied = "2f7bca2c-e073-4ef1-afd2-64640f5817cb"

    assert normalize_request_id(supplied) == supplied
    assert UUID(normalize_request_id("not-a-request-id"))


def test_request_id_middleware_propagates_context_and_header() -> None:
    request = RequestFactory().get("/health/live/", HTTP_X_REQUEST_ID="not-valid")

    def get_response(inner_request: HttpRequest) -> JsonResponse:
        return JsonResponse({"request_id": inner_request.request_id})  # type: ignore[attr-defined]

    response = RequestIDMiddleware(get_response)(request)

    assert isinstance(response, JsonResponse)
    assert UUID(response[REQUEST_ID_HEADER])
    assert response[REQUEST_ID_HEADER] == json.loads(response.content)["request_id"]
    assert get_request_id() is None


@pytest.mark.django_db
@override_settings(ROOT_URLCONF="tests.test_api_infrastructure")
def test_expected_api_error_uses_safe_standard_envelope() -> None:
    response = APIClient().get(
        "/conflict/", HTTP_X_REQUEST_ID="2f7bca2c-e073-4ef1-afd2-64640f5817cb"
    )

    assert response.status_code == status.HTTP_409_CONFLICT
    assert response[REQUEST_ID_HEADER] == "2f7bca2c-e073-4ef1-afd2-64640f5817cb"
    assert response.json() == {
        "error": {
            "code": "conflict",
            "message": "The target is not ready.",
            "details": {"state": "pending"},
            "request_id": "2f7bca2c-e073-4ef1-afd2-64640f5817cb",
        }
    }


@pytest.mark.django_db
@override_settings(ROOT_URLCONF="tests.test_api_infrastructure")
def test_unexpected_api_error_is_generic() -> None:
    response = APIClient().get("/broken/")

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.json()["error"]["code"] == "internal_error"
    assert "password" not in response.content.decode().lower()


@pytest.mark.django_db
@override_settings(ROOT_URLCONF="tests.test_api_infrastructure")
def test_validation_error_uses_stable_code_and_structured_details() -> None:
    response = APIClient().get("/validation/")

    error = response.json()["error"]
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert error["code"] == "validation_error"
    assert error["message"] == "One or more fields are invalid."
    assert error["details"]["email"][0]["message"] == "Enter a valid email address."


def test_json_formatter_redacts_sensitive_record_fields() -> None:
    token = set_request_id("2f7bca2c-e073-4ef1-afd2-64640f5817cb")
    try:
        record = logging.LogRecord(
            "test",
            logging.INFO,
            __file__,
            1,
            "Authorization: Bearer top-secret",
            (),
            None,
        )
        record.user_id = "user-1"
        output = JSONFormatter().format(record)
    finally:
        from common.logging.context import reset_request_id

        reset_request_id(token)

    parsed = json.loads(output)
    assert parsed["request_id"] == "2f7bca2c-e073-4ef1-afd2-64640f5817cb"
    assert "top-secret" not in output
    assert parsed["user_id"] == "user-1"
