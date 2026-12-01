"""Configuration validation tests."""

from __future__ import annotations

import pytest

from app.core.config import Settings

# NOTE: these tests pass values by ALIAS (e.g. SECRET_KEY=), not by
# field name (secret_key=). pydantic-settings silently lets the
# environment win over a field-name kwarg when the field has an alias
# — verified 2026-12-01: Settings(secret_key="") with SECRET_KEY set
# in the environment returns the env value. Passing by alias is the
# only way to override the environment in a test.


def test_production_without_secret_key_is_rejected() -> None:
    settings = Settings(environment="production", SECRET_KEY="")
    with pytest.raises(ValueError, match="SECRET_KEY"):
        settings.validate()


def test_production_with_secret_key_is_accepted() -> None:
    settings = Settings(environment="production", SECRET_KEY="test-secret")
    settings.validate()  # must not raise


def test_invalid_environment_is_rejected() -> None:
    with pytest.raises(ValueError, match="ENVIRONMENT"):
        Settings(environment="banana")


def test_frontend_url_is_in_allowed_origins() -> None:
    settings = Settings(FRONTEND_URL="http://localhost:3000")
    assert "http://localhost:3000" in settings.allowed_origins
