"""Authentication primitives: Argon2id password hashing + HS256 JWTs.

Cookie strategy (the one coherent strategy for BYTEVANTA — see also
``app/services/auth_service.py`` and docs/API_DESIGN.md):

- The JWT lives ONLY in an ``HttpOnly`` cookie named ``access_token``.
  It is never returned in a response body and never stored in
  ``localStorage`` by the frontend.
- Cookie flags: ``HttpOnly``, ``SameSite=Lax``, ``Path=/``,
  ``Max-Age=3600``; ``Secure=True`` only when
  ``ENVIRONMENT=production`` (local dev is plain HTTP).
- The frontend fetches with ``credentials: "include"``.
- CSRF position (Stage 2, stated honestly): ``SameSite=Lax`` blocks
  cross-site cookie sends on the POSTs that change state, and the
  auth endpoints are POST-only for state changes. That is the Stage 2
  position; a synchroniser CSRF token is a Stage 3+ addition.
- There is deliberately NO ``Authorization: Bearer`` fallback: a
  cookie-or-Bearer hybrid would let a leaked token be replayed from
  anywhere, so auth is cookie-only.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from app.core.config import get_settings

_password_hasher = PasswordHasher()  # Argon2id defaults


def hash_password(password: str) -> str:
    """Hash a plaintext password with Argon2id. Never store plaintext."""
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Constant-time-ish Argon2id verification; False on any mismatch."""
    try:
        return _password_hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False
    except Exception:
        # Malformed/legacy hash — treat as a failed verification,
        # never as an internal error the client can probe.
        return False


def create_access_token(user_id: uuid.UUID, username: str) -> str:
    """Short-lived HS256 JWT. Payload carries no sensitive data."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "username": username,
        "type": "access",
        "iat": now,
        "exp": now
        + timedelta(minutes=settings.access_token_expire_minutes),
    }
    return jwt.encode(
        payload, settings.secret_key, algorithm=settings.jwt_algorithm
    )


def decode_access_token(token: str) -> dict | None:
    """Verify signature, expiry and the ``type == "access"`` claim.

    Returns the payload dict, or ``None`` for any invalid token
    (bad signature, expired, wrong type, malformed). Callers turn
    ``None`` into a generic 401 — they must not distinguish why.
    """
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.PyJWTError:
        return None
    if payload.get("type") != "access":
        return None
    if not payload.get("sub"):
        return None
    return payload
