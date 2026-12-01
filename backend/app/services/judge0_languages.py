"""Judge0 language allowlist (Stage 3B).

The ONLY Judge0 language IDs the BYTEVANTA backend will ever submit.
Stage 3C must resolve every user-chosen language through
:func:`resolve_language` and must never accept a raw ``language_id``
from the browser — a client-supplied ID would let anyone execute
code in any of Judge0's 60+ languages, including ones BYTEVANTA
never reviewed.

Source of truth (verified 2026-12-01, against the PINNED release):
Judge0 CE v1.13.1, ``db/languages/active.rb`` at tag ``v1.13.1``
(https://github.com/judge0/judge0/blob/v1.13.1/db/languages/active.rb).
The live hosted instance at https://ce.judge0.com/languages reports
NEWER languages (C++ GCC 14.1.0 id 105, Python 3.13.2 id 109,
Java JDK 17.0.6 id 91, ...), but that instance runs Judge0 1.14.0 —
an unreleased master build. Those IDs do NOT exist in v1.13.1 and
must not be used until BYTEVANTA upgrades its pinned Judge0 version.

Known version gaps in v1.13.1 (documented honestly, not hidden):
- C++17: the newest C++ in v1.13.1 is GCC 9.2.0 (id 54). GCC 9
  supports C++17, but its default dialect is gnu++14, so Stage 3C
  MUST send compiler_options "-std=c++17 -O2" with every C++
  submission (Judge0 substitutes it into the compile command's
  ``%s`` placeholder). Without it, C++17 code may fail to compile.
- Python 3: the only Python 3 in v1.13.1 is 3.8.1 (id 71), which
  reached end-of-life in October 2024. No 3.10+ syntax (``match``,
  ``X | Y`` types, ...) will run. BYTEVANTA's Python starter
  template uses only 3.8-compatible features, so it runs as-is.
- Java 17: NO matching language exists in v1.13.1 — not even in
  Judge0 Extra CE 1.13.1 (which has Java OpenJDK 14.0.1, id 4).
  Java (JDK 17.0.6) id 91 exists only on master / the hosted 1.14.0
  instance. The allowlist therefore maps BYTEVANTA's "java" to
  Java (OpenJDK 13.0.1) id 62, flagged with ``version_gap=True``.
  BYTEVANTA's Java starter template (Scanner, System.out) compiles
  and runs on JDK 13, but records, sealed classes, text blocks and
  pattern matching will NOT compile. Stage 3C must not label
  results "Java 17" — the honest label is the runtime below — and
  the gap is a reason to upgrade Judge0 when a newer CE release
  ships, not a reason to run an unpinned master build.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Judge0Language:
    """One BYTEVANTA language mapped to one Judge0 language."""

    # BYTEVANTA's own key, matching the Stage 3A editor (frontend
    # src/lib/workspace.ts): "cpp" | "python" | "java".
    bytevanta_key: str
    # Display name shown in BYTEVANTA (the RUNTIME column is the
    # honest one; see version_gap below).
    display_name: str
    # Judge0 language id (v1.13.1) — the only value ever sent to Judge0.
    judge0_language_id: int
    # Judge0's exact language name in v1.13.1.
    judge0_language_name: str
    # Runtime actually provided by Judge0 v1.13.1.
    runtime_version: str
    # True when the runtime does not match BYTEVANTA's label
    # (currently only Java: BYTEVANTA says "Java 17", Judge0 v1.13.1
    # provides OpenJDK 13.0.1).
    version_gap: bool
    # What Stage 3C must do about the gap / runtime, if anything.
    notes: str


_CPP = Judge0Language(
    bytevanta_key="cpp",
    display_name="C++17",
    judge0_language_id=54,
    judge0_language_name="C++ (GCC 9.2.0)",
    runtime_version="GCC 9.2.0",
    version_gap=False,
    notes=(
        "Send compiler_options '-std=c++17 -O2' with every submission: "
        "GCC 9 defaults to gnu++14, and Judge0 substitutes the options "
        "into the compile command. C++17 itself is fully supported."
    ),
)

_PYTHON = Judge0Language(
    bytevanta_key="python",
    display_name="Python 3",
    judge0_language_id=71,
    judge0_language_name="Python (3.8.1)",
    runtime_version="Python 3.8.1",
    version_gap=True,
    notes=(
        "Python 3.8.1 only — it reached end-of-life in October 2024 "
        "and has no 3.10+ syntax. BYTEVANTA's Python template is "
        "3.8-compatible, so it runs as-is."
    ),
)

_JAVA = Judge0Language(
    bytevanta_key="java",
    display_name="Java 17",
    judge0_language_id=62,
    judge0_language_name="Java (OpenJDK 13.0.1)",
    runtime_version="OpenJDK 13.0.1",
    version_gap=True,
    notes=(
        "VERSION GAP: Judge0 CE v1.13.1 has no JDK 17 (id 91 exists "
        "only on master / hosted 1.14.0). Mapped to OpenJDK 13.0.1. "
        "BYTEVANTA's Java template runs on JDK 13, but records, "
        "sealed classes, text blocks and pattern matching will not "
        "compile. Do not label results 'Java 17'."
    ),
)

# The complete allowlist. Adding a language is a deliberate product
# decision: add an entry here AND a Stage 3A editor language AND a
# starter template — never from a client-supplied id.
ALLOWLIST: tuple[Judge0Language, ...] = (_CPP, _PYTHON, _JAVA)

_BY_KEY: dict[str, Judge0Language] = {lang.bytevanta_key: lang for lang in ALLOWLIST}

# The only Judge0 language ids this codebase will ever submit.
ALLOWED_JUDGE0_LANGUAGE_IDS: frozenset[int] = frozenset(
    lang.judge0_language_id for lang in ALLOWLIST
)


def resolve_language(bytevanta_key: str) -> Judge0Language:
    """Map a BYTEVANTA language key to its Judge0 language.

    Raises ValueError for anything not in the allowlist — including
    raw Judge0 ids and language names. Stage 3C must call this on
    the server side, after authentication, and use ONLY the returned
    ``judge0_language_id`` when talking to Judge0.
    """
    try:
        return _BY_KEY[bytevanta_key]
    except KeyError:
        allowed = sorted(_BY_KEY)
        raise ValueError(
            f"Unsupported language: {bytevanta_key!r}. "
            f"Allowed languages: {allowed}"
        ) from None


def is_allowed_judge0_language_id(language_id: int) -> bool:
    """True only for ids in the allowlist (defence in depth)."""
    return language_id in ALLOWED_JUDGE0_LANGUAGE_IDS
