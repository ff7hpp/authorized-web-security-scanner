from __future__ import annotations

import pytest
from django.test import Client

from common.middleware.request_id import REQUEST_ID_HEADER


@pytest.mark.django_db
def test_liveness_endpoint_returns_ok(client: Client) -> None:
    response = client.get("/health/live/")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response[REQUEST_ID_HEADER]


@pytest.mark.django_db
def test_readiness_endpoint_returns_ready(client: Client) -> None:
    response = client.get("/health/ready/")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}
