"""Auth endpoint tests: register / login / logout / me, JWT cookies,
rate limiting, and the generic-401 rule."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User

TEST_SECRET = "test-secret-key-for-tests-only"

REGISTER = {"username": "shivam", "email": "shivam@example.com", "password": "correct horse battery staple"}


def _register(client: TestClient, **overrides):
    body = dict(REGISTER)
    body.update(overrides)
    return client.post("/api/v1/auth/register", json=body)


def test_register_success_sets_cookie_and_hides_hash(client: TestClient) -> None:
    response = _register(client)
    assert response.status_code == 201
    body = response.json()
    assert body["user"]["username"] == "shivam"
    assert body["user"]["email"] == "shivam@example.com"
    assert "password_hash" not in body["user"]
    assert "password" not in body
    # JWT is in the HttpOnly cookie, never in the body.
    assert "access_token" not in body
    cookie = response.headers.get("set-cookie", "")
    assert "access_token=" in cookie
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "Max-Age=3600" in cookie
    # Development: no Secure flag (plain HTTP).
    assert "Secure" not in cookie


def test_register_duplicate_username_409(client: TestClient) -> None:
    assert _register(client).status_code == 201
    response = _register(client, email="other@example.com")
    assert response.status_code == 409
    assert "username" in response.json()["detail"].lower()


def test_register_duplicate_email_409(client: TestClient) -> None:
    assert _register(client).status_code == 201
    response = _register(client, username="othername")
    assert response.status_code == 409
    assert "email" in response.json()["detail"].lower()


def test_register_invalid_email_422(client: TestClient) -> None:
    response = _register(client, email="not-an-email")
    assert response.status_code == 422


def test_register_weak_password_422(client: TestClient) -> None:
    assert _register(client, password="short").status_code == 422
    assert _register(client, password="x" * 129).status_code == 422


def test_register_bad_username_422(client: TestClient) -> None:
    assert _register(client, username="ab").status_code == 422  # too short
    assert _register(client, username="a" * 31).status_code == 422  # too long
    assert _register(client, username="bad name!").status_code == 422  # charset


def test_login_success_sets_cookie_and_updates_last_login(
    client: TestClient, db_session: Session
) -> None:
    assert _register(client).status_code == 201
    user = db_session.scalar(select(User).where(User.username == "shivam"))
    assert user.last_login_at is None

    response = client.post(
        "/api/v1/auth/login",
        json={"identifier": "shivam@example.com", "password": REGISTER["password"]},
    )
    assert response.status_code == 200
    assert response.json()["user"]["username"] == "shivam"
    assert "access_token=" in response.headers.get("set-cookie", "")

    db_session.expire_all()
    user = db_session.scalar(select(User).where(User.username == "shivam"))
    assert user.last_login_at is not None


def test_login_by_username_works(client: TestClient) -> None:
    assert _register(client).status_code == 201
    response = client.post(
        "/api/v1/auth/login",
        json={"identifier": "shivam", "password": REGISTER["password"]},
    )
    assert response.status_code == 200


def test_login_wrong_password_401_generic(client: TestClient) -> None:
    assert _register(client).status_code == 201
    response = client.post(
        "/api/v1/auth/login",
        json={"identifier": "shivam", "password": "wrong password here"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_login_unknown_identifier_401_same_message(client: TestClient) -> None:
    # Unknown identifier must be indistinguishable from a wrong password.
    response = client.post(
        "/api/v1/auth/login",
        json={"identifier": "nobody@example.com", "password": "whatever123"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_inactive_account_cannot_login(
    client: TestClient, db_session: Session
) -> None:
    assert _register(client).status_code == 201
    user = db_session.scalar(select(User).where(User.username == "shivam"))
    user.is_active = False
    db_session.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={"identifier": "shivam", "password": REGISTER["password"]},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_me_requires_auth(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_me_returns_profile_with_cookie(client: TestClient) -> None:
    assert _register(client).status_code == 201
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 200
    body = response.json()
    assert body["username"] == "shivam"
    assert "password_hash" not in body


def test_me_rejects_invalid_jwt(client: TestClient) -> None:
    client.cookies.set("access_token", "this.is.not.a.jwt")
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_me_rejects_expired_jwt(client: TestClient) -> None:
    assert _register(client).status_code == 201
    me = client.get("/api/v1/auth/me").json()
    payload = {
        "sub": me["id"],
        "username": "shivam",
        "type": "access",
        "iat": datetime.now(timezone.utc) - timedelta(hours=2),
        "exp": datetime.now(timezone.utc) - timedelta(hours=1),
    }
    token = jwt.encode(payload, TEST_SECRET, algorithm="HS256")
    client.cookies.set("access_token", token)
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_me_rejects_wrong_type_jwt(client: TestClient) -> None:
    assert _register(client).status_code == 201
    me = client.get("/api/v1/auth/me").json()
    payload = {
        "sub": me["id"],
        "username": "shivam",
        "type": "refresh",  # not "access"
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    token = jwt.encode(payload, TEST_SECRET, algorithm="HS256")
    client.cookies.set("access_token", token)
    assert client.get("/api/v1/auth/me").status_code == 401


def test_logout_clears_cookie(client: TestClient) -> None:
    assert _register(client).status_code == 201
    assert client.get("/api/v1/auth/me").status_code == 200
    response = client.post("/api/v1/auth/logout")
    assert response.status_code == 200
    assert response.json()["detail"] == "Logged out"
    assert client.get("/api/v1/auth/me").status_code == 401


def test_login_rate_limit_blocks_after_repeated_failures(client: TestClient) -> None:
    assert _register(client).status_code == 201
    # Fresh limiter state for this identifier: 10 failures allowed,
    # the 11th is 429 with Retry-After.
    identifier = "ratelimit-user"
    _register(client, username=identifier, email="ratelimit@example.com")
    for _ in range(10):
        response = client.post(
            "/api/v1/auth/login",
            json={"identifier": identifier, "password": "wrong password"},
        )
        assert response.status_code == 401
    response = client.post(
        "/api/v1/auth/login",
        json={"identifier": identifier, "password": "wrong password"},
    )
    assert response.status_code == 429
    assert "retry-after" in response.headers


def test_password_is_argon2_hash_not_plaintext(
    client: TestClient, db_session: Session
) -> None:
    assert _register(client).status_code == 201
    user = db_session.scalar(select(User).where(User.username == "shivam"))
    assert user.password_hash != REGISTER["password"]
    assert user.password_hash.startswith("$argon2id$")
