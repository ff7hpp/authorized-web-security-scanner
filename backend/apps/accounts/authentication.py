"""Bearer JWT authentication backed by current account-state checks."""

from __future__ import annotations

from typing import Any

from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from common.errors.exceptions import APIError

from .models import User
from .services import account_is_active, parse_access_token


class JWTAuthentication(BaseAuthentication):
    """Accept only short-lived, signed Bearer access tokens."""

    keyword = b"bearer"

    def authenticate_header(self, request: Any) -> str:
        return "Bearer"

    def authenticate(self, request: Any) -> tuple[User, str] | None:
        authorization = get_authorization_header(request).split()
        if not authorization:
            return None
        if len(authorization) != 2 or authorization[0].lower() != self.keyword:
            raise AuthenticationFailed("Authentication is required.")
        try:
            user_id = parse_access_token(authorization[1].decode("utf-8"))
            user = User.objects.get(pk=user_id)
        except (APIError, UnicodeDecodeError, User.DoesNotExist) as exc:
            raise AuthenticationFailed("Authentication is required.") from exc
        if not account_is_active(user):
            raise AuthenticationFailed("Authentication is required.")
        return user, "access"
