"""Shared test fixtures.

Test database: the real PostgreSQL when ``BYTEVANTA_TEST_DATABASE_URL``
is set (this is how the suite is run in this environment — Postgres
16 via pgserver), otherwise a temp SQLite file per session. Either
way the test database is isolated from any dev database: tables are
created fresh per session and every row is deleted after each test.

The app under test gets its ``get_db`` dependency overridden to the
test session factory, so HTTP tests exercise the real routes against
the test database.
"""

from __future__ import annotations

import os
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

TEST_DB_URL = os.environ.get("BYTEVANTA_TEST_DATABASE_URL")
if TEST_DB_URL is None:
    _tmpdir = tempfile.mkdtemp(prefix="bytevanta_test_")
    TEST_DB_URL = f"sqlite:///{_tmpdir}/test.db"

os.environ.setdefault("ENVIRONMENT", "development")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-tests-only")
os.environ["DATABASE_URL"] = TEST_DB_URL

from app.core.config import get_settings  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import get_db  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture(scope="session")
def engine():
    engine = create_engine(
        TEST_DB_URL,
        connect_args={"check_same_thread": False}
        if TEST_DB_URL.startswith("sqlite")
        else {},
    )
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@pytest.fixture
def db_session(session_factory) -> Session:
    session = session_factory()
    yield session
    session.close()


@pytest.fixture(autouse=True)
def clean_db(db_session: Session):
    """Delete every row after each test (FK-safe order)."""
    yield
    for table in reversed(Base.metadata.sorted_tables):
        db_session.execute(table.delete())
    db_session.commit()


@pytest.fixture(autouse=True)
def _clear_cookies(client: TestClient):
    """Cookies persist on the session-scoped TestClient — clear them
    before (and after) each test so auth state never leaks."""
    client.cookies.clear()
    yield
    client.cookies.clear()


@pytest.fixture(scope="session")
def client(session_factory) -> TestClient:
    get_settings.cache_clear()
    app = create_app()

    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


@pytest.fixture
def seeded(db_session: Session):
    """Seed the 20 catalogue problems into the test DB."""
    from app.db.seed import seed

    seed(db_session)
    return db_session
