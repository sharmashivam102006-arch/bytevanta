"""Environment-based configuration (Pydantic Settings).

Every value comes from the environment or ``.env`` — nothing secret is
hardcoded here. ``SECRET_KEY`` has no default: the app refuses to start
in production without one (see ``validate``), and in development an
empty key only permits the unsigned, auth-free Stage 1 endpoints.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # populate_by_name=True: code/tests may use field names (secret_key)
    # while the environment uses the aliases (SECRET_KEY).
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", populate_by_name=True
    )

    environment: str = Field(default="development")
    debug: bool = Field(default=False)

    # No default secret. Set SECRET_KEY in .env / hosting env vars.
    secret_key: str = Field(default="", alias="SECRET_KEY")

    # Optional in Stage 1: no models exist yet, so the database is
    # legitimately unconfigured until Stage 2. Health reports this.
    database_url: str | None = Field(default=None, alias="DATABASE_URL")
    redis_url: str | None = Field(default=None, alias="REDIS_URL")

    frontend_url: str = Field(
        default="http://localhost:3000", alias="FRONTEND_URL"
    )
    backend_url: str = Field(
        default="http://localhost:8000", alias="BACKEND_URL"
    )

    # Self-hosted Judge0 CE (Stage 3B: infrastructure preparation).
    # Base URL of the Judge0 API, e.g. http://127.0.0.1:2358 for a
    # local Docker deployment (see infrastructure/docker/ and
    # docs/JUDGE0_SETUP.md). None until Judge0 is running; the
    # backend treats Judge0 as unavailable until then.
    # SECURITY: this URL is backend-only. It must never be sent to
    # the browser — the frontend never calls Judge0 directly.
    judge0_base_url: str | None = Field(
        default=None, alias="JUDGE0_BASE_URL"
    )

    # Judge0 API authentication token (Stage 3B). Must match the
    # AUTHN_TOKEN value in Judge0's judge0.conf. Sent as the
    # X-Auth-Token header on every backend -> Judge0 request.
    # Upstream Judge0 ships with authentication DISABLED; BYTEVANTA
    # requires it. Never commit a real value; set it in .env / the
    # hosting environment only.
    judge0_auth_token: str | None = Field(
        default=None, alias="JUDGE0_AUTH_TOKEN"
    )

    # Timeout (seconds) for backend -> Judge0 HTTP calls. Judge0
    # itself enforces per-submission CPU/wall limits; this is only
    # the socket timeout for reaching the API at all.
    judge0_timeout_seconds: float = Field(
        default=5.0, alias="JUDGE0_TIMEOUT_SECONDS"
    )

    # Stage 2 auth: JWT access tokens (HS256) carried in an HttpOnly
    # cookie (see app/core/security.py). The production SECRET_KEY
    # guard in validate() applies to auth too — the app refuses to
    # start in production with an empty key.
    access_token_expire_minutes: int = Field(
        default=60, alias="ACCESS_TOKEN_EXPIRE_MINUTES"
    )
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")

    cors_origins: list[str] = Field(default_factory=list)

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, value: str) -> str:
        allowed = {"development", "staging", "production"}
        if value not in allowed:
            raise ValueError(f"ENVIRONMENT must be one of {sorted(allowed)}")
        return value

    @field_validator("judge0_timeout_seconds")
    @classmethod
    def validate_judge0_timeout(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("JUDGE0_TIMEOUT_SECONDS must be positive")
        return value

    def validate(self) -> None:
        """Fail fast on unsafe production configuration."""
        if self.environment == "production" and not self.secret_key:
            raise ValueError(
                "SECRET_KEY must be set when ENVIRONMENT=production"
            )

    @property
    def judge0_enabled(self) -> bool:
        """True only when a Judge0 base URL is configured.

        Stage 3B wires the setting; Stage 3C is the first stage
        that may actually call Judge0.
        """
        return bool(self.judge0_base_url)

    @property
    def allowed_origins(self) -> list[str]:
        origins = list(self.cors_origins)
        if self.frontend_url not in origins:
            origins.append(self.frontend_url)
        return origins


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.validate()
    return settings
