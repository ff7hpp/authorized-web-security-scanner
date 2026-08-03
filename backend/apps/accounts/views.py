"""HTTP endpoints for account lifecycle operations."""

from __future__ import annotations

from typing import Any, cast

from django.conf import settings
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.models import update_last_login
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.middleware.csrf import get_token
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response

from common.api.views import BaseAPIView
from common.errors.codes import ErrorCode
from common.errors.exceptions import APIError
from common.permissions import ActiveUserPermission
from common.services.rate_limits import RateLimiter

from .models import AccountToken, AuthSession, User
from .serializers import (
    ChangePasswordSerializer,
    EmailSerializer,
    LoginSerializer,
    PasswordResetSerializer,
    RegistrationSerializer,
    TokenSerializer,
    UserSerializer,
    UserUpdateSerializer,
)
from .services import (
    account_is_active,
    consume_account_token,
    create_account_token,
    create_refresh_session,
    issue_access_token,
    record_auth_event,
    revoke_session,
    revoke_user_sessions,
    rotate_refresh_session,
)


def _rate_limiter() -> RateLimiter:
    module_name, class_name = settings.AUTH_RATE_LIMITER.rsplit(".", 1)
    module = __import__(module_name, fromlist=[class_name])
    return cast(RateLimiter, getattr(module, class_name)())


def enforce_rate_limit(request: Request, action: str) -> None:
    source = request.META.get("REMOTE_ADDR", "unknown")
    decision = _rate_limiter().check(f"auth:{action}:{source}", limit=10, window_seconds=60)
    if not decision.allowed:
        raise APIError(
            "Too many requests. Try again later.",
            code=ErrorCode.RATE_LIMIT_EXCEEDED,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        )


def _refresh_cookie(response: Response, credential: str) -> None:
    response.set_cookie(
        settings.AUTH_REFRESH_COOKIE_NAME,
        credential,
        max_age=settings.AUTH_REFRESH_TOKEN_SECONDS,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
        path=settings.AUTH_REFRESH_COOKIE_PATH,
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        settings.AUTH_REFRESH_COOKIE_NAME,
        path=settings.AUTH_REFRESH_COOKIE_PATH,
        samesite="Lax",
    )


def _access_payload(user: User) -> dict[str, Any]:
    return {
        "access_token": issue_access_token(user),
        "token_type": "Bearer",
        "expires_in": settings.AUTH_ACCESS_TOKEN_SECONDS,
    }


def _authenticated_user(request: Request) -> User:
    return cast(User, request.user)


class RegistrationView(BaseAPIView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        enforce_rate_limit(request, "register")
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            user = User.objects.create_user(
                username=serializer.validated_data["username"],
                email=serializer.validated_data["email"],
                password=serializer.validated_data["password"],
                role=User.Role.USER,
                account_status=User.AccountStatus.PENDING_VERIFICATION,
                terms_accepted_at=timezone.now(),
                terms_version=serializer.validated_data["terms_version"],
            )
            create_account_token(user, AccountToken.Purpose.VERIFY_EMAIL)
            record_auth_event("auth.registration", "success", user=user)
        return self.success(
            {"user": UserSerializer(user).data, "email_verification_required": True},
            status=status.HTTP_201_CREATED,
        )


@method_decorator(ensure_csrf_cookie, name="dispatch")
class LoginView(BaseAPIView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        enforce_rate_limit(request, "login")
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identifier = serializer.validated_data["identifier"]
        user = User.objects.filter(email__iexact=identifier).first()
        if user is None:
            user = User.objects.filter(username__iexact=identifier).first()
        password = serializer.validated_data["password"]
        password_valid = user.check_password(password) if user else False
        if not password_valid or user is None or not account_is_active(user):
            record_auth_event("auth.login", "denied", user=user)
            raise APIError(
                "Invalid credentials.",
                code=ErrorCode.INVALID_CREDENTIALS,
                status_code=status.HTTP_401_UNAUTHORIZED,
            )
        _, credential = create_refresh_session(user, request)
        update_last_login(User, user)
        record_auth_event("auth.login", "success", user=user)
        response = self.success({**_access_payload(user), "user": UserSerializer(user).data})
        _refresh_cookie(response, credential)
        get_token(request)
        return response


@method_decorator(csrf_protect, name="dispatch")
class RefreshTokenView(BaseAPIView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        enforce_rate_limit(request, "refresh")
        credential = request.COOKIES.get(settings.AUTH_REFRESH_COOKIE_NAME, "")
        user, next_credential = rotate_refresh_session(credential, request)
        response = self.success(_access_payload(user))
        _refresh_cookie(response, next_credential)
        return response


@method_decorator(csrf_protect, name="dispatch")
class LogoutView(BaseAPIView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        credential = request.COOKIES.get(settings.AUTH_REFRESH_COOKIE_NAME, "")
        from .services import _digest

        session = (
            AuthSession.objects.select_related("user")
            .filter(credential_digest=_digest(credential))
            .first()
        )
        if session is not None:
            revoke_session(session, "logout")
            record_auth_event("auth.logout", "success", user=session.user)
        response = Response(status=status.HTTP_204_NO_CONTENT)
        _clear_refresh_cookie(response)
        return response


class LogoutAllView(BaseAPIView):
    permission_classes = [ActiveUserPermission]

    def post(self, request: Request) -> Response:
        user = _authenticated_user(request)
        revoke_user_sessions(user, "logout_all")
        record_auth_event("auth.logout_all", "success", user=user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class EmailVerificationConfirmView(BaseAPIView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        enforce_rate_limit(request, "email_verification")
        serializer = TokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = consume_account_token(
            serializer.validated_data["token"], AccountToken.Purpose.VERIFY_EMAIL
        )
        user = token.user
        if user.account_status != User.AccountStatus.PENDING_VERIFICATION:
            raise APIError(
                "The token is invalid or expired.",
                code=ErrorCode.INVALID_TOKEN,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        user.email_verified_at = timezone.now()
        user.account_status = User.AccountStatus.ACTIVE
        user.save(update_fields=["email_verified_at", "account_status", "updated_at"])
        record_auth_event("auth.email_verification", "success", user=user)
        return self.success({"email_verified": True, "account_status": user.account_status})


class EmailVerificationResendView(BaseAPIView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        enforce_rate_limit(request, "email_verification_resend")
        serializer = EmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email__iexact=serializer.validated_data["email"]).first()
        if user and user.email_verified_at is None and user.is_active:
            create_account_token(user, AccountToken.Purpose.VERIFY_EMAIL)
            record_auth_event("auth.email_verification_resend", "accepted", user=user)
        return self.success(
            {"message": "If the account is eligible, verification instructions will be sent."},
            status=status.HTTP_202_ACCEPTED,
        )


class PasswordResetRequestView(BaseAPIView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        enforce_rate_limit(request, "password_reset")
        serializer = EmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email__iexact=serializer.validated_data["email"]).first()
        if user and account_is_active(user):
            create_account_token(user, AccountToken.Purpose.RESET_PASSWORD)
            record_auth_event("auth.password_reset_requested", "accepted", user=user)
        return self.success(
            {"message": "If the account is eligible, password reset instructions will be sent."},
            status=status.HTTP_202_ACCEPTED,
        )


class PasswordResetConfirmView(BaseAPIView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        def validate_for_user(user: User) -> None:
            try:
                validate_password(serializer.validated_data["new_password"], user)
            except DjangoValidationError as exc:
                raise ValidationError({"new_password": list(exc.messages)}) from exc

        token = consume_account_token(
            serializer.validated_data["token"],
            AccountToken.Purpose.RESET_PASSWORD,
            before_consume=validate_for_user,
        )
        user = token.user
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        revoke_user_sessions(user, "password_reset")
        record_auth_event("auth.password_reset", "success", user=user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class CurrentUserView(BaseAPIView):
    permission_classes = [ActiveUserPermission]

    def get(self, request: Request) -> Response:
        return self.success(UserSerializer(_authenticated_user(request)).data)

    def patch(self, request: Request) -> Response:
        user = _authenticated_user(request)
        serializer = UserUpdateSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        record_auth_event("auth.profile_updated", "success", user=user)
        return self.success(UserSerializer(user).data)


class ChangePasswordView(BaseAPIView):
    permission_classes = [ActiveUserPermission]

    def post(self, request: Request) -> Response:
        user = _authenticated_user(request)
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        if not user.check_password(serializer.validated_data["current_password"]):
            raise APIError(
                "Current password is incorrect.",
                code=ErrorCode.INVALID_CREDENTIALS,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        revoke_user_sessions(user, "password_changed")
        update_session_auth_hash(request, user)
        record_auth_event("auth.password_changed", "success", user=user)
        return Response(status=status.HTTP_204_NO_CONTENT)
