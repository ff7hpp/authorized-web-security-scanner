"""Environment and deployment configuration validation."""

from __future__ import annotations

from collections.abc import Mapping, Sequence


class ConfigurationError(RuntimeError):
    """Raised when deployment configuration is missing or unsafe."""


def require_env(name: str, environ: Mapping[str, str]) -> str:
    """Return a required environment value without including its value in errors."""

    value = environ.get(name, "").strip()
    if not value:
        raise ConfigurationError(f"Required environment variable is missing: {name}")
    return value


def validate_production_configuration(
    *,
    secret_key: str,
    debug: bool,
    allowed_hosts: Sequence[str],
    cors_allowed_origins: Sequence[str],
    csrf_trusted_origins: Sequence[str],
) -> None:
    """Reject production settings that would expose or weaken the service."""

    if debug:
        raise ConfigurationError("DJANGO_DEBUG must be false in production")
    if not secret_key.strip() or secret_key == "local-development-secret-replace-me":
        raise ConfigurationError("DJANGO_SECRET_KEY must be replaced in production")
    if not allowed_hosts or "*" in allowed_hosts:
        raise ConfigurationError("DJANGO_ALLOWED_HOSTS must contain explicit hosts in production")
    if not cors_allowed_origins or "*" in cors_allowed_origins:
        raise ConfigurationError("CORS_ALLOWED_ORIGINS must be restricted in production")
    if not csrf_trusted_origins or "*" in csrf_trusted_origins:
        raise ConfigurationError("CSRF_TRUSTED_ORIGINS must be restricted in production")
