from __future__ import annotations

from types import SimpleNamespace
from typing import Any, cast

import pytest
from django.db import IntegrityError
from django.test import RequestFactory
from rest_framework import status
from rest_framework.request import Request

from apps.accounts.models import User
from common.pagination import StandardPagination
from common.permissions import ActiveUserPermission, OwnerPermission, StaffPermission
from common.services import (
    AuditEvent,
    NoOpAuditRecorder,
    NoOpRateLimiter,
    RateLimitDecision,
    atomic,
    on_commit,
)
from common.testing.api import assert_error_response, assert_success_response
from common.testing.factories import UserFactory


def test_rate_limit_and_audit_interfaces_are_explicit_no_ops() -> None:
    decision = NoOpRateLimiter().check("user:1", limit=10, window_seconds=60)
    event = AuditEvent(action="test.created", outcome="success")

    assert decision == RateLimitDecision(allowed=True)
    NoOpAuditRecorder().record(event)


def test_api_test_helpers_assert_public_envelopes() -> None:
    success = SimpleNamespace(
        status_code=status.HTTP_201_CREATED,
        json=lambda: {"data": {"id": "resource"}},
    )
    error = SimpleNamespace(
        status_code=status.HTTP_409_CONFLICT,
        json=lambda: {
            "error": {
                "code": "conflict",
                "message": "Conflict.",
                "details": {},
                "request_id": "2f7bca2c-e073-4ef1-afd2-64640f5817cb",
            }
        },
    )

    assert assert_success_response(success, status_code=status.HTTP_201_CREATED) == {
        "id": "resource"
    }
    assert_error_response(error, code="conflict", status_code=status.HTTP_409_CONFLICT)


@pytest.mark.django_db
def test_transaction_helper_rolls_back_on_error() -> None:
    with pytest.raises(IntegrityError):
        with atomic():
            user = UserFactory.create()
            User.objects.create(username=user.username, email="other@example.test")

    assert not User.objects.filter(username=user.username).exists()


@pytest.mark.django_db(transaction=True)
def test_on_commit_runs_after_transaction_commit() -> None:
    completed: list[str] = []

    with atomic():
        on_commit(lambda: completed.append("committed"))
        assert completed == []

    assert completed == ["committed"]


def test_permission_bases_enforce_account_and_ownership_boundaries() -> None:
    owner = SimpleNamespace(is_authenticated=True, is_active=True, is_staff=False)
    request = cast(Request, SimpleNamespace(user=owner))
    resource = type("Resource", (), {"owner": owner})()

    assert ActiveUserPermission().has_permission(request, None)
    assert not StaffPermission().has_permission(request, None)
    assert OwnerPermission().has_object_permission(request, None, resource)


def test_standard_pagination_uses_documented_defaults() -> None:
    paginator = StandardPagination()

    assert paginator.page_size == 20
    assert paginator.page_size_query_param == "page_size"
    assert paginator.max_page_size == 100


def test_standard_pagination_returns_documented_collection_metadata() -> None:
    request = Request(RequestFactory().get("/items/?page=2&page_size=10"))
    paginator = StandardPagination()
    page: list[int] = cast(Any, paginator).paginate_queryset(list(range(45)), request)

    assert page == list(range(10, 20))
    response = paginator.get_paginated_response(page)

    assert response.data["pagination"] == {
        "page": 2,
        "page_size": 10,
        "total_items": 45,
        "total_pages": 5,
        "next": "/items/?page=3&page_size=10",
        "previous": "/items/?page_size=10",
    }
