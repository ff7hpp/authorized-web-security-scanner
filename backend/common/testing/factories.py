"""Dependency-light factories for backend tests."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from apps.accounts.models import User


class UserFactory:
    """Create users without adding a third-party factory dependency."""

    @classmethod
    def build(cls, **overrides: Any) -> User:
        identifier = uuid4().hex[:12]
        values = {
            "username": f"user-{identifier}",
            "email": f"user-{identifier}@example.test",
            "is_active": True,
            "is_staff": False,
        }
        values.update(overrides)
        return User(**values)

    @classmethod
    def create(cls, password: str = "test-password-not-for-production", **overrides: Any) -> User:
        user = cls.build(**overrides)
        user.set_password(password)
        user.save()
        return user
