"""Auth service — registration, login, logout, token cookies.

Abuse protection: a small in-memory login rate limiter (no new
infra). At most ``MAX_FAILED_ATTEMPTS`` failed logins per
(identifier + client IP) in ``WINDOW``; further attempts get 429
with a ``Retry-After`` header. Attempts are pruned lazily on each
check. This is per-process memory: it restarts empty with the
process and does not survive a multi-worker deploy — that is the
documented Stage 2 limit; a Redis-backed limiter is a later-stage
change, not a silent one.
"""

from __future__ import annotations

import threading
import time
from collections import defaultdict

from fastapi import HTTPException, Request, Response
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories import user_repository
from app.schemas.auth import AuthResponse, UserPublic

COOKIE_NAME = "access_token"
MAX_FAILED_ATTEMPTS = 10
WINDOW_SECONDS = 15 * 60  # 15 minutes


class LoginRateLimiter:
    """In-memory failed-login limiter, keyed by (identifier, IP)."""

    def __init__(
        self,
        max_attempts: int = MAX_FAILED_ATTEMPTS,
        window_seconds: int = WINDOW_SECONDS,
    ) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._attempts: dict[tuple[str, str], list[float]] = defaultdict(list)
        self._lock = threading.Lock()

    def _prune(self, key: tuple[str, str], now: float) -> None:
        cutoff = now - self.window_seconds
        self._attempts[key] = [t for t in self._attempts[key] if t > cutoff]
        if not self._attempts[key]:
            del self._attempts[key]

    def is_blocked(self, identifier: str, client_ip: str) -> bool:
        key = (identifier.lower(), client_ip)
        now = time.monotonic()
        with self._lock:
            self._prune(key, now)
            return len(self._attempts.get(key, [])) >= self.max_attempts

    def record_failure(self, identifier: str, client_ip: str) -> None:
        key = (identifier.lower(), client_ip)
        now = time.monotonic()
        with self._lock:
            self._prune(key, now)
            self._attempts[key].append(now)

    def record_success(self, identifier: str, client_ip: str) -> None:
        key = (identifier.lower(), client_ip)
        with self._lock:
            self._attempts.pop(key, None)

    def retry_after_seconds(self, identifier: str, client_ip: str) -> int:
        key = (identifier.lower(), client_ip)
        now = time.monotonic()
        with self._lock:
            attempts = self._attempts.get(key, [])
            if not attempts:
                return 0
            oldest = min(attempts)
            return max(1, int(self.window_seconds - (now - oldest)))


# One process-wide limiter instance.
login_rate_limiter = LoginRateLimiter()


def _client_ip(request: Request) -> str:
    if request.client is not None:
        return request.client.host
    return "unknown"


def set_auth_cookie(response: Response, token: str) -> None:
    """Set the HttpOnly access-token cookie.

    ``Secure`` only in production (local dev is plain HTTP);
    ``SameSite=Lax``; ``Path=/``; ``Max-Age`` matches the JWT expiry.
    """
    settings = get_settings()
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.environment == "production",
        samesite="lax",
        path="/",
        max_age=settings.access_token_expire_minutes * 60,
    )


def clear_auth_cookie(response: Response) -> None:
    settings = get_settings()
    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        secure=settings.environment == "production",
        samesite="lax",
        httponly=True,
    )


def register_user(
    db: Session, *, username: str, email: str, password: str, full_name: str | None
) -> User:
    """Create a user. Duplicate username/email -> 409.

    Saying "username already taken" / "email already registered" on
    register is fine — registration is not an enumeration oracle the
    way login is, and the message tells the user what to fix.
    """
    if user_repository.get_by_username(db, username) is not None:
        raise HTTPException(status_code=409, detail="Username already taken")
    if user_repository.get_by_email(db, email) is not None:
        raise HTTPException(status_code=409, detail="Email already registered")
    return user_repository.create(
        db,
        username=username,
        email=email,
        password_hash=hash_password(password),
        full_name=full_name,
    )


def authenticate_user(
    db: Session, request: Request, *, identifier: str, password: str
) -> User:
    """Login. Every failure path returns the same generic 401 —
    unknown identifier, wrong password, or inactive account are
    deliberately indistinguishable, so login cannot enumerate users.
    """
    client_ip = _client_ip(request)
    if login_rate_limiter.is_blocked(identifier, client_ip):
        raise HTTPException(
            status_code=429,
            detail="Too many failed login attempts. Try again later.",
            headers={
                "Retry-After": str(
                    login_rate_limiter.retry_after_seconds(
                        identifier, client_ip
                    )
                )
            },
        )

    user = user_repository.get_by_identifier(db, identifier)
    if (
        user is None
        or not user.is_active
        or not verify_password(password, user.password_hash)
    ):
        login_rate_limiter.record_failure(identifier, client_ip)
        raise HTTPException(status_code=401, detail="Invalid credentials")

    login_rate_limiter.record_success(identifier, client_ip)
    return user_repository.update_last_login(db, user)


def issue_auth_response(user: User) -> tuple[AuthResponse, str]:
    """Build the response body + the JWT to set as a cookie.

    The token is never in the body — only in the HttpOnly cookie.
    """
    token = create_access_token(user.id, user.username)
    return AuthResponse(user=UserPublic.model_validate(user)), token


def get_user_from_token(db: Session, token: str | None) -> User | None:
    """Decode a cookie token and load its user; None if anything is
    off (missing/invalid/expired token, unknown or inactive user)."""
    if not token:
        return None
    payload = decode_access_token(token)
    if payload is None:
        return None
    try:
        from uuid import UUID

        user_id = UUID(payload["sub"])
    except (KeyError, ValueError, AttributeError):
        return None
    user = user_repository.get_by_id(db, user_id)
    if user is None or not user.is_active:
        return None
    return user
