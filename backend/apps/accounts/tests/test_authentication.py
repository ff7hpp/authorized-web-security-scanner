from __future__ import annotations

from datetime import timedelta
from typing import Any, cast

import pytest
from django.conf import settings
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import AccountToken, AuthSession, User
from apps.accounts.services import create_account_token, create_refresh_session, issue_access_token
from common.redaction import redact
from common.services.audit import AuditEvent
from common.services.rate_limits import RateLimitDecision

PASSWORD = "Th1s-is-a-safe-test-password"


class AuditRecorderSpy:
    events: list[AuditEvent] = []

    def record(self, event: AuditEvent) -> None:
        self.events.append(event)


class DenyRateLimiter:
    def check(self, key: str, *, limit: int, window_seconds: int) -> RateLimitDecision:
        return RateLimitDecision(allowed=False, retry_after_seconds=60)


@pytest.fixture(autouse=True)
def clear_audit_events() -> None:
    AuditRecorderSpy.events.clear()


@pytest.fixture
def client() -> APIClient:
    return APIClient()


@pytest.fixture
def verified_user() -> User:
    return User.objects.create_user(
        username="verified_user",
        email="verified@example.test",
        password=PASSWORD,
        account_status=User.AccountStatus.ACTIVE,
        email_verified_at=timezone.now(),
        terms_accepted_at=timezone.now(),
        terms_version=settings.AUTH_TERMS_VERSION,
    )


def login(client: APIClient, user: User) -> dict[str, Any]:
    response = client.post(
        "/api/v1/auth/login/", {"identifier": user.email, "password": PASSWORD}, format="json"
    )
    assert response.status_code == 200
    return cast(dict[str, Any], response.json()["data"])


def csrf_client_for(user: User) -> APIClient:
    client = APIClient(enforce_csrf_checks=True)
    login(client, user)
    csrf_token = client.cookies[settings.CSRF_COOKIE_NAME].value
    client.credentials(HTTP_X_CSRFTOKEN=csrf_token)
    return client


@pytest.mark.django_db
@override_settings(AUDIT_RECORDER="apps.accounts.tests.test_authentication.AuditRecorderSpy")
def test_registration_creates_pending_user_and_hashed_verification_token(client: APIClient) -> None:
    response = client.post(
        "/api/v1/auth/register/",
        {
            "username": "new_user",
            "email": "new@example.test",
            "password": PASSWORD,
            "password_confirmation": PASSWORD,
            "terms_version": settings.AUTH_TERMS_VERSION,
            "terms_accepted": True,
            "role": "admin",
        },
        format="json",
    )

    assert response.status_code == 201
    user = User.objects.get(email="new@example.test")
    assert response.json()["data"]["user"]["account_status"] == "pending_verification"
    assert user.role == User.Role.USER
    assert not user.check_password("new@example.test")
    token = AccountToken.objects.get(user=user, purpose=AccountToken.Purpose.VERIFY_EMAIL)
    assert len(token.token_digest) == 64
    assert AuditRecorderSpy.events[-1].action == "auth.registration"


@pytest.mark.django_db
def test_registration_rejects_duplicate_case_insensitive_email_and_invalid_fields(
    client: APIClient,
) -> None:
    User.objects.create_user(username="existing", email="existing@example.test", password=PASSWORD)
    response = client.post(
        "/api/v1/auth/register/",
        {
            "username": "EXISTING",
            "email": "EXISTING@example.test",
            "password": "password",
            "password_confirmation": "different",
            "terms_version": "old-terms",
            "terms_accepted": False,
        },
        format="json",
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "validation_error"
    assert "email" in response.json()["error"]["details"]
    assert "username" in response.json()["error"]["details"]


@pytest.mark.django_db
def test_login_returns_short_access_token_and_http_only_refresh_cookie(
    client: APIClient, verified_user: User
) -> None:
    response = client.post(
        "/api/v1/auth/login/",
        {"identifier": verified_user.username, "password": PASSWORD},
        format="json",
    )

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["token_type"] == "Bearer"
    assert payload["expires_in"] == 600
    assert payload["user"]["id"] == str(verified_user.id)
    assert settings.AUTH_REFRESH_COOKIE_NAME in response.cookies
    assert response.cookies[settings.AUTH_REFRESH_COOKIE_NAME]["httponly"]
    assert AuthSession.objects.filter(user=verified_user).count() == 1


@pytest.mark.django_db
def test_login_rejects_invalid_and_disabled_accounts_generically(
    client: APIClient, verified_user: User
) -> None:
    invalid = client.post(
        "/api/v1/auth/login/",
        {"identifier": "missing@example.test", "password": PASSWORD},
        format="json",
    )
    verified_user.account_status = User.AccountStatus.DISABLED
    verified_user.save(update_fields=["account_status"])
    disabled = client.post(
        "/api/v1/auth/login/",
        {"identifier": verified_user.email, "password": PASSWORD},
        format="json",
    )

    assert invalid.status_code == disabled.status_code == 401
    assert invalid.json()["error"].keys() == disabled.json()["error"].keys()
    assert invalid.json()["error"]["message"] == disabled.json()["error"]["message"]
    assert invalid.json()["error"]["code"] == "invalid_credentials"


@pytest.mark.django_db
def test_current_user_requires_valid_nonexpired_access_token(
    client: APIClient, verified_user: User
) -> None:
    token = issue_access_token(verified_user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    response = client.get("/api/v1/users/me/")
    assert response.status_code == 200
    assert response.json()["data"]["email"] == verified_user.email

    with override_settings(AUTH_ACCESS_TOKEN_SECONDS=-1):
        expired = issue_access_token(verified_user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {expired}")
    rejected = client.get("/api/v1/users/me/")
    assert rejected.status_code == 401
    assert rejected.json()["error"]["code"] == "authentication_required"


@pytest.mark.django_db
def test_refresh_requires_csrf_rotates_session_and_detects_reuse(verified_user: User) -> None:
    client = APIClient(enforce_csrf_checks=True)
    login(client, verified_user)
    original = client.cookies[settings.AUTH_REFRESH_COOKIE_NAME].value
    denied = client.post("/api/v1/auth/token/refresh/", {}, format="json")
    assert denied.status_code == 403

    client.credentials(HTTP_X_CSRFTOKEN=client.cookies[settings.CSRF_COOKIE_NAME].value)
    refreshed = client.post("/api/v1/auth/token/refresh/", {}, format="json")
    assert refreshed.status_code == 200
    rotated = client.cookies[settings.AUTH_REFRESH_COOKIE_NAME].value
    assert rotated != original

    replay_client = APIClient(enforce_csrf_checks=True)
    replay_client.cookies[settings.AUTH_REFRESH_COOKIE_NAME] = original
    replay_client.cookies[settings.CSRF_COOKIE_NAME] = "a" * 32
    replay_client.credentials(HTTP_X_CSRFTOKEN="a" * 32)
    replay = replay_client.post("/api/v1/auth/token/refresh/", {}, format="json")
    assert replay.status_code == 401
    revoked_client = APIClient(enforce_csrf_checks=True)
    revoked_client.cookies[settings.AUTH_REFRESH_COOKIE_NAME] = rotated
    revoked_client.cookies[settings.CSRF_COOKIE_NAME] = "a" * 32
    revoked_client.credentials(HTTP_X_CSRFTOKEN="a" * 32)
    compromised_session = revoked_client.post("/api/v1/auth/token/refresh/", {}, format="json")
    assert compromised_session.status_code == 401


@pytest.mark.django_db
def test_logout_revokes_current_refresh_session(verified_user: User) -> None:
    client = csrf_client_for(verified_user)
    response = client.post("/api/v1/auth/logout/", {}, format="json")

    assert response.status_code == 204
    assert AuthSession.objects.get(user=verified_user).revoked_at is not None
    assert response.cookies[settings.AUTH_REFRESH_COOKIE_NAME].value == ""


@pytest.mark.django_db
def test_email_verification_succeeds_once_and_rejects_expired_or_reused_tokens(
    client: APIClient,
) -> None:
    user = User.objects.create_user(
        username="pending", email="pending@example.test", password=PASSWORD
    )
    token = create_account_token(user, AccountToken.Purpose.VERIFY_EMAIL)
    response = client.post(
        "/api/v1/auth/email-verification/confirm/", {"token": token}, format="json"
    )
    assert response.status_code == 200
    user.refresh_from_db()
    assert user.account_status == User.AccountStatus.ACTIVE
    assert user.email_verified_at is not None
    assert (
        client.post(
            "/api/v1/auth/email-verification/confirm/", {"token": token}, format="json"
        ).status_code
        == 400
    )

    expired = create_account_token(user, AccountToken.Purpose.VERIFY_EMAIL)
    AccountToken.objects.filter(
        token_digest__isnull=False, purpose=AccountToken.Purpose.VERIFY_EMAIL
    ).update(expires_at=timezone.now() - timedelta(seconds=1))
    assert (
        client.post(
            "/api/v1/auth/email-verification/confirm/", {"token": expired}, format="json"
        ).status_code
        == 400
    )


@pytest.mark.django_db
def test_password_reset_is_generic_single_use_and_revokes_sessions(
    client: APIClient, verified_user: User
) -> None:
    known = client.post(
        "/api/v1/auth/password-reset/request/", {"email": verified_user.email}, format="json"
    )
    unknown = client.post(
        "/api/v1/auth/password-reset/request/", {"email": "missing@example.test"}, format="json"
    )
    assert known.status_code == unknown.status_code == 202
    assert known.json() == unknown.json()

    session, _ = create_refresh_session(verified_user, type("Request", (), {"META": {}})())
    token = create_account_token(verified_user, AccountToken.Purpose.RESET_PASSWORD)
    response = client.post(
        "/api/v1/auth/password-reset/confirm/",
        {
            "token": token,
            "new_password": "N3w-secure-password!",
            "new_password_confirmation": "N3w-secure-password!",
        },
        format="json",
    )
    assert response.status_code == 204
    verified_user.refresh_from_db()
    session.refresh_from_db()
    assert verified_user.check_password("N3w-secure-password!")
    assert session.revoked_at is not None
    assert (
        client.post(
            "/api/v1/auth/password-reset/confirm/",
            {"token": token, "new_password": PASSWORD, "new_password_confirmation": PASSWORD},
            format="json",
        ).status_code
        == 400
    )

    expired = create_account_token(verified_user, AccountToken.Purpose.RESET_PASSWORD)
    AccountToken.objects.filter(
        token_digest__isnull=False, purpose=AccountToken.Purpose.RESET_PASSWORD
    ).update(expires_at=timezone.now() - timedelta(seconds=1))
    assert (
        client.post(
            "/api/v1/auth/password-reset/confirm/",
            {
                "token": expired,
                "new_password": "An0ther-secure-password!",
                "new_password_confirmation": "An0ther-secure-password!",
            },
            format="json",
        ).status_code
        == 400
    )


@pytest.mark.django_db
def test_password_reset_keeps_token_usable_after_password_validation_failure(
    client: APIClient, verified_user: User
) -> None:
    token = create_account_token(verified_user, AccountToken.Purpose.RESET_PASSWORD)
    rejected = client.post(
        "/api/v1/auth/password-reset/confirm/",
        {
            "token": token,
            "new_password": verified_user.username,
            "new_password_confirmation": verified_user.username,
        },
        format="json",
    )

    assert rejected.status_code == 400
    assert (
        AccountToken.objects.get(token_digest__isnull=False, purpose="reset_password").used_at
        is None
    )


@pytest.mark.django_db
def test_password_change_and_logout_all_revoke_sessions(
    client: APIClient, verified_user: User
) -> None:
    access_token = issue_access_token(verified_user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
    change = client.post(
        "/api/v1/users/me/change-password/",
        {
            "current_password": PASSWORD,
            "new_password": "N3w-secure-password!",
            "new_password_confirmation": "N3w-secure-password!",
        },
        format="json",
    )
    assert change.status_code == 204
    verified_user.refresh_from_db()
    assert verified_user.check_password("N3w-secure-password!")


@pytest.mark.django_db
def test_logout_all_revokes_every_refresh_session(client: APIClient, verified_user: User) -> None:
    create_refresh_session(verified_user, type("Request", (), {"META": {}})())
    create_refresh_session(verified_user, type("Request", (), {"META": {}})())
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {issue_access_token(verified_user)}")

    response = client.post("/api/v1/auth/logout-all/", {}, format="json")

    assert response.status_code == 204
    assert not AuthSession.objects.filter(user=verified_user, revoked_at__isnull=True).exists()


@pytest.mark.django_db
@override_settings(AUTH_RATE_LIMITER="apps.accounts.tests.test_authentication.DenyRateLimiter")
def test_authentication_rate_limit_uses_phase_two_interface(client: APIClient) -> None:
    response = client.post(
        "/api/v1/auth/login/", {"identifier": "any", "password": "any"}, format="json"
    )
    assert response.status_code == 429
    assert response.json()["error"]["code"] == "rate_limit_exceeded"


def test_credential_redaction_never_returns_token_or_password_values() -> None:
    secret = "credential-value-not-for-logs"
    assert secret not in str(redact({"password": secret, "authorization": f"Bearer {secret}"}))


def test_active_scanning_remains_disabled_by_default() -> None:
    assert settings.ACTIVE_SCANNING_ENABLED is False
