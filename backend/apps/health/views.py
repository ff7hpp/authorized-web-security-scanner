from __future__ import annotations

from django.conf import settings
from django.db import connection
from django.http import HttpRequest
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@permission_classes([AllowAny])
def liveness(request: HttpRequest) -> Response:
    return Response({"status": "ok"})


@api_view(["GET"])
@permission_classes([AllowAny])
def readiness(request: HttpRequest) -> Response:
    ready = _database_ready() and _redis_ready()
    return Response({"status": "ready" if ready else "not_ready"}, status=200 if ready else 503)


def _database_ready() -> bool:
    try:
        connection.ensure_connection()
    except Exception:
        return False
    return True


def _redis_ready() -> bool:
    if not settings.HEALTH_CHECK_REDIS:
        return True

    from redis import Redis

    try:
        client = Redis.from_url(settings.REDIS_URL, socket_connect_timeout=1, socket_timeout=1)
        return bool(client.ping())
    except Exception:
        return False
