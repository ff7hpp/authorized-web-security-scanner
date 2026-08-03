from __future__ import annotations

from datetime import UTC, datetime

import pytest

from common.configuration import ConfigurationError, require_env, validate_production_configuration
from common.identifiers import isoformat_utc, new_uuid, parse_uuid
from common.redaction import redact, sanitize_log_string


def test_uuid_and_timestamp_conventions_are_stable() -> None:
    identifier = new_uuid()

    assert parse_uuid(str(identifier)) == identifier
    assert isoformat_utc(datetime(2026, 8, 3, 12, 30, 0, tzinfo=UTC)) == "2026-08-03T12:30:00Z"


def test_redaction_handles_nested_sensitive_values_and_log_injection() -> None:
    value = {"Authorization": "Bearer top-secret", "nested": [{"password": "secret"}]}

    assert redact(value) == {
        "Authorization": "[REDACTED]",
        "nested": [{"password": "[REDACTED]"}],
    }
    assert "\n" not in sanitize_log_string("fake-prefix\nsecret")


def test_require_env_rejects_missing_values_without_disclosing_value() -> None:
    with pytest.raises(ConfigurationError, match="REQUIRED_VALUE") as exc_info:
        require_env("REQUIRED_VALUE", {})

    assert "secret" not in str(exc_info.value).lower()


def test_production_configuration_rejects_unsafe_defaults() -> None:
    with pytest.raises(ConfigurationError, match="DJANGO_SECRET_KEY"):
        validate_production_configuration(
            secret_key="local-development-secret-replace-me",
            debug=False,
            allowed_hosts=["example.com"],
            cors_allowed_origins=["https://app.example.com"],
            csrf_trusted_origins=["https://app.example.com"],
        )
