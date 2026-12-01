"""Minimal Judge0 client utilities (Stage 3B).

Connection validation ONLY. There is deliberately no submission
function here — no code is sent to Judge0 in Stage 3B, no
submission model or endpoint exists yet, and nothing in this module
executes anything. Stage 3C will build the submission flow on top
of :func:`check_judge0` and :func:`judge0_headers`.

Design notes:
- Uses only the Python standard library (``urllib``) — no new
  dependency was added for a two-endpoint health check.
- The Judge0 base URL and auth token come from Settings
  (``JUDGE0_BASE_URL`` / ``JUDGE0_AUTH_TOKEN``). Both are
  backend-only: the token is never logged, never returned in an API
  response, and never sent to the browser.
- The only endpoint used is ``GET /about`` (public on Judge0; it
  returns ``{"version": "1.13.1", ...}``). It proves the server is
  reachable and reports the version BYTEVANTA is actually talking
  to, so a version drift is visible instead of silent.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from app.core.config import Settings

# Judge0's authentication header (upstream default AUTHN_HEADER).
# The value is the AUTHN_TOKEN from judge0.conf, mirrored into the
# backend as JUDGE0_AUTH_TOKEN. Upstream ships auth DISABLED;
# BYTEVANTA requires it (see docs/JUDGE0_SETUP.md).
JUDGE0_AUTH_HEADER = "X-Auth-Token"

# The Judge0 version BYTEVANTA pins (see infrastructure/docker/).
EXPECTED_JUDGE0_VERSION = "1.13.1"


@dataclass(frozen=True)
class Judge0Status:
    """Result of a Judge0 connectivity check."""

    reachable: bool
    base_url: str | None
    version: str | None
    # Human-readable reason when not reachable / version mismatched.
    # Never contains the auth token.
    error: str | None = None

    @property
    def version_matches(self) -> bool:
        """True when the server reports the pinned version."""
        return self.version == EXPECTED_JUDGE0_VERSION


def judge0_headers(auth_token: str | None) -> dict[str, str]:
    """Headers for a backend -> Judge0 request.

    Returns the auth header only when a token is configured.
    Callers must never pass a token that came from the browser.
    """
    headers = {"Accept": "application/json"}
    if auth_token:
        headers[JUDGE0_AUTH_HEADER] = auth_token
    return headers


def check_judge0(
    base_url: str | None,
    auth_token: str | None = None,
    timeout_seconds: float = 5.0,
) -> Judge0Status:
    """Check that a Judge0 server is reachable and report its version.

    Pure function of its arguments (no Settings access), so it is
    trivially testable. Returns a status object — never raises for
    network failures; those are the normal "Judge0 is down" case.
    """
    if not base_url:
        return Judge0Status(
            reachable=False,
            base_url=None,
            version=None,
            error="Judge0 is not configured (JUDGE0_BASE_URL is empty)",
        )

    url = base_url.rstrip("/") + "/about"
    request = urllib.request.Request(
        url, headers=judge0_headers(auth_token), method="GET"
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return Judge0Status(
            reachable=False,
            base_url=base_url,
            version=None,
            error=f"Judge0 returned HTTP {exc.code} for GET /about",
        )
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return Judge0Status(
            reachable=False,
            base_url=base_url,
            version=None,
            error=f"Could not reach Judge0 at {base_url}: {exc}",
        )
    except (ValueError, UnicodeDecodeError):
        return Judge0Status(
            reachable=False,
            base_url=base_url,
            version=None,
            error="Judge0 returned a non-JSON response for GET /about",
        )

    version = payload.get("version") if isinstance(payload, dict) else None
    if not isinstance(version, str) or not version:
        return Judge0Status(
            reachable=False,
            base_url=base_url,
            version=None,
            error="Judge0 /about response has no version field",
        )
    if version != EXPECTED_JUDGE0_VERSION:
        return Judge0Status(
            reachable=True,
            base_url=base_url,
            version=version,
            error=(
                f"Judge0 version {version} does not match the pinned "
                f"version {EXPECTED_JUDGE0_VERSION} — check the "
                "deployment before submitting code"
            ),
        )
    return Judge0Status(
        reachable=True, base_url=base_url, version=version, error=None
    )


def check_judge0_from_settings(settings: Settings) -> Judge0Status:
    """Check Judge0 using the application Settings (Stage 3C entry point)."""
    return check_judge0(
        settings.judge0_base_url,
        auth_token=settings.judge0_auth_token,
        timeout_seconds=settings.judge0_timeout_seconds,
    )
