"""Versioned account API routes."""

from django.urls import path

from .views import (
    ChangePasswordView,
    CurrentUserView,
    EmailVerificationConfirmView,
    EmailVerificationResendView,
    LoginView,
    LogoutAllView,
    LogoutView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    RefreshTokenView,
    RegistrationView,
)

urlpatterns = [
    path("auth/register/", RegistrationView.as_view()),
    path("auth/login/", LoginView.as_view()),
    path("auth/logout/", LogoutView.as_view()),
    path("auth/logout-all/", LogoutAllView.as_view()),
    path("auth/token/refresh/", RefreshTokenView.as_view()),
    path("auth/email-verification/confirm/", EmailVerificationConfirmView.as_view()),
    path("auth/email-verification/resend/", EmailVerificationResendView.as_view()),
    path("auth/password-reset/request/", PasswordResetRequestView.as_view()),
    path("auth/password-reset/confirm/", PasswordResetConfirmView.as_view()),
    path("users/me/", CurrentUserView.as_view()),
    path("users/me/change-password/", ChangePasswordView.as_view()),
]
