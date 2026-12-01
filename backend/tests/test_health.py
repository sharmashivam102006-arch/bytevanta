"""Health endpoint tests."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_root_health_returns_ok(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "bytevanta-api"
    assert body["version"] == "0.1.0"
    assert body["environment"] == "development"
    # Tests configure a test database (Postgres when available, else
    # temp SQLite), so health honestly reports "ok" now. Stage 1
    # expected "not-configured" because no DATABASE_URL was set.
    assert body["database"] == "ok"


def test_versioned_health_returns_ok(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_unknown_route_returns_404_with_detail(client: TestClient) -> None:
    response = client.get("/api/v1/no-such-route")
    assert response.status_code == 404
    assert "detail" in response.json()
