"""Judge0 preparation tests (Stage 3B).

Covers only what Stage 3B built: the language allowlist, the new
Settings, and the connection-validation utility. There is no
submission flow to test yet — no code is sent to Judge0 anywhere.
Live Judge0 execution is NOT tested here (no Docker in this
environment); see docs/STAGE-3B-ACCEPTANCE-REPORT.md.
"""

from __future__ import annotations

import io
import json
import urllib.error
from pathlib import Path
from unittest import mock

import pytest

from app.core.config import Settings
from app.services import judge0_client
from app.services.judge0_client import Judge0Status, check_judge0
from app.services.judge0_languages import (
    ALLOWED_JUDGE0_LANGUAGE_IDS,
    resolve_language,
)

# ---------------------------------------------------------------------------
# Language allowlist
# ---------------------------------------------------------------------------


def test_allowlist_has_exactly_three_languages() -> None:
    assert ALLOWED_JUDGE0_LANGUAGE_IDS == {54, 62, 71}


def test_cpp_maps_to_gcc_9_2_0() -> None:
    lang = resolve_language("cpp")
    assert lang.judge0_language_id == 54
    assert lang.judge0_language_name == "C++ (GCC 9.2.0)"
    assert lang.runtime_version == "GCC 9.2.0"
    assert not lang.version_gap


def test_python_maps_to_3_8_1() -> None:
    lang = resolve_language("python")
    assert lang.judge0_language_id == 71
    assert lang.judge0_language_name == "Python (3.8.1)"
    assert lang.runtime_version == "Python 3.8.1"
    # Python 3.8 is the only Python 3 in Judge0 CE v1.13.1.
    assert lang.version_gap


def test_java_maps_to_openjdk_13_with_documented_gap() -> None:
    lang = resolve_language("java")
    assert lang.judge0_language_id == 62
    assert lang.judge0_language_name == "Java (OpenJDK 13.0.1)"
    assert lang.runtime_version == "OpenJDK 13.0.1"
    # JDK 17 (id 91) does NOT exist in Judge0 CE v1.13.1.
    assert lang.version_gap
    assert "13" in lang.notes


def test_newer_hosted_ce_ids_are_not_allowed() -> None:
    # These ids exist on the live hosted instance (Judge0 1.14.0) but
    # NOT in the pinned v1.13.1 release. Accepting them would submit
    # to languages the pinned Judge0 does not have.
    for language_id in (91, 100, 105, 109, 113):
        assert language_id not in ALLOWED_JUDGE0_LANGUAGE_IDS


def test_unknown_language_key_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unsupported language"):
        resolve_language("rust")


def test_raw_judge0_id_is_not_a_valid_key() -> None:
    # A client must never be able to pass a raw Judge0 id through.
    with pytest.raises(ValueError, match="Unsupported language"):
        resolve_language("54")


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------


def test_judge0_settings_default_to_unconfigured() -> None:
    settings = Settings()
    assert settings.judge0_base_url is None
    assert settings.judge0_auth_token is None
    assert settings.judge0_timeout_seconds == 5.0
    assert settings.judge0_enabled is False


def test_judge0_enabled_when_base_url_is_set() -> None:
    settings = Settings(JUDGE0_BASE_URL="http://127.0.0.1:2358")
    assert settings.judge0_enabled is True


def test_judge0_timeout_must_be_positive() -> None:
    with pytest.raises(ValueError, match="JUDGE0_TIMEOUT_SECONDS"):
        Settings(JUDGE0_TIMEOUT_SECONDS=0)


# ---------------------------------------------------------------------------
# Connection validation (urllib mocked — no live Judge0 here)
# ---------------------------------------------------------------------------


class _FakeResponse(io.BytesIO):
    def __enter__(self):  # type: ignore[no-untyped-def]
        return self

    def __exit__(self, *args):  # type: ignore[no-untyped-def]
        self.close()
        return False


def _mock_urlopen(payload: dict, status: int = 200):
    response = _FakeResponse(json.dumps(payload).encode("utf-8"))
    response.status = status  # type: ignore[attr-defined]
    return mock.patch(
        "urllib.request.urlopen", return_value=response
    )


def test_check_judge0_reports_pinned_version() -> None:
    with _mock_urlopen({"version": "1.13.1"}):
        status = check_judge0("http://127.0.0.1:2358")
    assert status == Judge0Status(
        reachable=True,
        base_url="http://127.0.0.1:2358",
        version="1.13.1",
        error=None,
    )
    assert status.version_matches is True


def test_check_judge0_flags_version_drift() -> None:
    with _mock_urlopen({"version": "1.14.0"}):
        status = check_judge0("http://127.0.0.1:2358")
    assert status.reachable is True
    assert status.version == "1.14.0"
    assert status.version_matches is False
    assert "1.13.1" in (status.error or "")


def test_check_judge0_unconfigured() -> None:
    status = check_judge0(None)
    assert status.reachable is False
    assert "not configured" in (status.error or "")


def test_check_judge0_unreachable() -> None:
    with mock.patch(
        "urllib.request.urlopen",
        side_effect=urllib.error.URLError("connection refused"),
    ):
        status = check_judge0("http://127.0.0.1:2358")
    assert status.reachable is False
    assert status.version is None


def test_check_judge0_http_error() -> None:
    with mock.patch(
        "urllib.request.urlopen",
        side_effect=urllib.error.HTTPError(
            url="http://127.0.0.1:2358/about",
            code=401,
            msg="Unauthorized",
            hdrs=None,
            fp=None,
        ),
    ):
        status = check_judge0("http://127.0.0.1:2358")
    assert status.reachable is False
    assert "401" in (status.error or "")


def test_check_judge0_sends_auth_header_when_configured() -> None:
    captured: dict = {}

    def fake_urlopen(request, timeout=None):  # type: ignore[no-untyped-def]
        captured["headers"] = dict(request.header_items())
        return _FakeResponse(b'{"version": "1.13.1"}')

    with mock.patch("urllib.request.urlopen", side_effect=fake_urlopen):
        status = check_judge0(
            "http://127.0.0.1:2358", auth_token="secret-token-123"
        )
    assert status.reachable is True
    # urllib normalises header casing ("X-auth-token"); compare
    # case-insensitively — the header IS sent, just re-cased.
    lowered = {k.lower(): v for k, v in captured["headers"].items()}
    assert lowered.get("x-auth-token") == "secret-token-123"


def test_check_judge0_sends_no_auth_header_without_token() -> None:
    captured: dict = {}

    def fake_urlopen(request, timeout=None):  # type: ignore[no-untyped-def]
        captured["headers"] = dict(request.header_items())
        return _FakeResponse(b'{"version": "1.13.1"}')

    with mock.patch("urllib.request.urlopen", side_effect=fake_urlopen):
        check_judge0("http://127.0.0.1:2358")
    lowered = {k.lower() for k in captured["headers"]}
    assert "x-auth-token" not in lowered


def test_error_messages_never_contain_the_token() -> None:
    with mock.patch(
        "urllib.request.urlopen",
        side_effect=urllib.error.URLError("connection refused"),
    ):
        status = check_judge0(
            "http://127.0.0.1:2358", auth_token="secret-token-123"
        )
    assert "secret-token-123" not in (status.error or "")


# ---------------------------------------------------------------------------
# Repo guard: the Judge0 URL must never reach the browser
# ---------------------------------------------------------------------------


def test_frontend_never_references_judge0() -> None:
    # The invariant is about ACCESS, not the name: the landing page
    # may say "Self-hosted Judge0 CE" as product copy, but the
    # frontend must never contain the Judge0 URL, its port, its
    # config file, or its auth token — nothing that would let a
    # browser call Judge0 directly.
    forbidden = (
        "JUDGE0_BASE_URL",
        "JUDGE0_AUTH_TOKEN",
        "X-Auth-Token",
        "judge0.conf",
        "2358",
    )
    repo_root = Path(__file__).resolve().parents[2]
    frontend_src = repo_root / "frontend" / "src"
    offenders = []
    for path in frontend_src.rglob("*"):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        hits = [token for token in forbidden if token in text]
        if hits:
            offenders.append(f"{path.relative_to(repo_root)}: {hits}")
    assert offenders == [], (
        "Judge0 access details must never reach the frontend — the "
        f"browser must not be able to call Judge0 directly: {offenders}"
    )
