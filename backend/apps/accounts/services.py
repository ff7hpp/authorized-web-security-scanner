"""Authentication lifecycle services with no raw credential persistence."""

from __future__ import annotations

import hashlib
import secrets
from collections.abc import Callable
from datetime import timedelta
from typing import Any, cast
from uuid import UUID

import jwt
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework import status

from common.errors.codes import ErrorCode
from common.errors.exceptions import APIError
from common.logging.context import get_request_id
from common.redaction import sanitize_log_string
from common.services.audit import AuditEvent, AuditRecorder

from .models import AccountToken, AuthSession, User


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _audit_recorder() -> AuditRecorder:
    recorder_class = settings.AUDIT_RECORDER
    module_name, class_name = recorder_class.rsplit(".", 1)
    module = __import__(module_name, fromlist=[class_name])
    return cast(AuditRecorder, getattr(module, class_name)())


def record_auth_event(action: str, outcome: str, *, user: User | None = None) -> None:
    """Send only safe identifiers to Phase 2's audit interface."""

    _audit_recorder().record(
        AuditEvent(
            action=action,
            outcome=outcome,
            actor_id=str(user.id) if user else None,
            resource_id=str(user.id) if user else None,
            request_id=get_request_id(),
        )
    )


def account_is_active(user: User) -> bool:
    return bool(
        user.is_active
        and user.account_status == User.AccountStatus.ACTIVE
        and user.email_verified_at is not None
    )


def create_account_token(user: User, purpose: str) -> str:
    """Rotate purpose-specific one-time tokens and return raw token only to delivery code."""

    raw_token = secrets.token_urlsafe(32)
    now = timezone.now()
    ttl_seconds = (
        settings.AUTH_EMAIL_VERIFICATION_TOKEN_SECONDS
        if purpose == AccountToken.Purpose.VERIFY_EMAIL
        else settings.AUTH_PASSWORD_RESET_TOKEN_SECONDS
    )
    with transaction.atomic():
        AccountToken.objects.filter(
            user=user,
            purpose=purpose,
            used_at__isnull=True,
            revoked_at__isnull=True,
        ).update(revoked_at=now)
        AccountToken.objects.create(
            user=user,
            purpose=purpose,
            token_digest=_digest(raw_token),
            expires_at=now + timedelta(seconds=ttl_seconds),
        )
    return raw_token


def consume_account_token(
    raw_token: str,
    purpose: str,
    *,
    before_consume: Callable[[User], None] | None = None,
) -> AccountToken:
    """Atomically consume a valid single-use token, without exposing failure details."""

    with transaction.atomic():
        token = (
            AccountToken.objects.select_for_update()
            .select_related("user")
            .filter(token_digest=_digest(raw_token), purpose=purpose)
            .first()
        )
        if token is None:
            raise APIError(
                "The token is invalid or expired.",
                code=ErrorCode.INVALID_TOKEN,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        token.attempt_count += 1
        if token.used_at or token.revoked_at or token.expires_at <= timezone.now():
            token.save(update_fields=["attempt_count"])
            raise APIError(
                "The token is invalid or expired.",
                code=ErrorCode.INVALID_TOKEN,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        if before_consume is not None:
            before_consume(token.user)
        token.used_at = timezone.now()
        token.save(update_fields=["attempt_count", "used_at"])
        return token


def create_refresh_session(user: User, request: Any) -> tuple[AuthSession, str]:
    """Create one opaque, hash-only refresh credential for a verified account."""

    secret = secrets.token_urlsafe(32)
    session = AuthSession(
        user=user,
        expires_at=timezone.now() + timedelta(seconds=settings.AUTH_REFRESH_TOKEN_SECONDS),
        ip_address=request.META.get("REMOTE_ADDR") or None,
        user_agent=sanitize_log_string(request.META.get("HTTP_USER_AGENT", ""), max_length=500),
    )
    raw_credential = f"{session.id}.{secret}"
    session.credential_digest = _digest(raw_credential)
    session.save()
    return session, raw_credential


def revoke_session(session: AuthSession, reason: str) -> None:
    if session.revoked_at is None:
        session.revoked_at = timezone.now()
        session.revoke_reason = reason
        session.save(update_fields=["revoked_at", "revoke_reason"])


def revoke_user_sessions(user: User, reason: str) -> None:
    AuthSession.objects.filter(user=user, revoked_at__isnull=True).update(
        revoked_at=timezone.now(), revoke_reason=reason
    )


def rotate_refresh_session(raw_credential: str, request: Any) -> tuple[User, str]:
    """Rotate a refresh session; a rotated-token replay revokes remaining sessions."""

    rejected_user: User | None = None
    reuse_detected = False
    with transaction.atomic():
        session = (
            AuthSession.objects.select_for_update()
            .select_related("user")
            .filter(credential_digest=_digest(raw_credential))
            .first()
        )
        if session is None:
            rejected_user = None
        elif session.revoked_at is not None:
            if session.revoke_reason == "rotated":
                revoke_user_sessions(session.user, "refresh_reuse_detected")
                reuse_detected = True
            rejected_user = session.user
        elif session.expires_at <= timezone.now() or not account_is_active(session.user):
            revoke_session(session, "expired_or_inactive")
            rejected_user = session.user
        else:
            revoke_session(session, "rotated")
            session.last_used_at = timezone.now()
            session.save(update_fields=["last_used_at"])
            _, credential = create_refresh_session(session.user, request)
            record_auth_event("auth.refresh", "success", user=session.user)
            return session.user, credential

    if reuse_detected:
        record_auth_event("auth.refresh_reuse", "denied", user=rejected_user)
    raise APIError(
        "Authentication is required.",
        code=ErrorCode.AUTHENTICATION_REQUIRED,
        status_code=status.HTTP_401_UNAUTHORIZED,
    )


def issue_access_token(user: User) -> str:
    now = timezone.now()
    return jwt.encode(
        {
            "sub": str(user.id),
            "type": "access",
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(seconds=settings.AUTH_ACCESS_TOKEN_SECONDS)).timestamp()),
            "jti": secrets.token_hex(16),
        },
        settings.SECRET_KEY,
        algorithm="HS256",
    )


def parse_access_token(token: str) -> UUID:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=["HS256"],
            options={"require": ["exp", "iat", "sub"]},
        )
        if payload.get("type") != "access":
            raise jwt.InvalidTokenError
        return UUID(str(payload["sub"]))
    except (jwt.PyJWTError, ValueError) as exc:
        raise APIError(
            "Authentication is required.",
            code=ErrorCode.AUTHENTICATION_REQUIRED,
            status_code=status.HTTP_401_UNAUTHORIZED,
        ) from exc
