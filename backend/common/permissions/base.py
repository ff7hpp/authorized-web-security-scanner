"""Small permission primitives for future protected resources."""

from __future__ import annotations

from typing import Any

from rest_framework.permissions import BasePermission
from rest_framework.request import Request


class AuthenticatedPermission(BasePermission):
    """Allow only authenticated principals."""

    message = "Authentication is required."

    def has_permission(self, request: Request, view: Any) -> bool:
        return bool(request.user and request.user.is_authenticated)


class ActiveUserPermission(AuthenticatedPermission):
    """Allow only authenticated users whose account is active."""

    message = "An active account is required."

    def has_permission(self, request: Request, view: Any) -> bool:
        return super().has_permission(request, view) and bool(request.user.is_active)


class EmailVerifiedPermission(ActiveUserPermission):
    """Allow only active accounts with a confirmed email address."""

    message = "Email verification is required."

    def has_permission(self, request: Request, view: Any) -> bool:
        return bool(
            super().has_permission(request, view)
            and getattr(request.user, "email_verified_at", None)
            and getattr(request.user, "account_status", None) == "active"
        )


class StaffPermission(ActiveUserPermission):
    """Allow only active staff users."""

    message = "Staff permission is required."

    def has_permission(self, request: Request, view: Any) -> bool:
        return super().has_permission(request, view) and bool(request.user.is_staff)


class OwnerPermission(ActiveUserPermission):
    """Require object ownership after authentication and account checks."""

    owner_attribute = "owner"

    def has_object_permission(self, request: Request, view: Any, obj: Any) -> bool:
        owner = getattr(obj, self.owner_attribute, None)
        return owner == request.user
