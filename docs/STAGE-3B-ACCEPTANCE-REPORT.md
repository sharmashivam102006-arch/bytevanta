# BYTEVANTA — Stage 3B Acceptance Report

**Stage:** 3B — Self-hosted Judge0 CE Infrastructure (preparation only)
**Date:** 2026-12-01
**Status:** COMPLETE as infrastructure preparation. **Execution NOT VERIFIED**
— no Judge0 container has ever been started in this environment.

> The one sentence that matters: everything Judge0 needs to run is
> now on disk, pinned, hardened and statically validated — but
> nothing has run. Docker is not installed in this VM, and the VM
> does not have enough free RAM to run Judge0 anyway. Do not claim
> execution works until it has been run on a Docker host.

## 0. Scope (what this stage is and is not)

**In scope (done):** Judge0 CE research from the official sources,
dedicated Compose file + hardened config, backend settings +
connection-validation utility + language allowlist, static
validation, documentation.

**Out of scope (not done, not started):** submission API, submission
DB model, hidden-test evaluation, frontend Run/Submit activation,
any Celery work, Stage 3C. No git commit was made (Shivam reviews
and commits himself; the repo still has zero commits).

## 1. Verdict table — all 15 brief items

| # | Brief item | Category | Outcome |
| --- | --- | --- | --- |
| 1 | Consult CURRENT official Judge0 CE docs before choosing anything; pin versions; record pages/versions/date | IMPLEMENTED | Judge0 CE **v1.13.1** pinned (latest official release, 2024-04-18). 9 official sources consulted 2026-12-01, listed in §2. No image tag, env var or config was invented. |
| 2 | Architecture: API service, workers, own Redis, own Postgres, separate from app DB; internal networking, health checks, startup deps, volumes, restart policies; expose only what must be reachable; never expose internal Redis/Postgres; no source/secrets mounts | IMPLEMENTED | 4 services in a dedicated Compose file; Judge0's Postgres + Redis are its own, on an `internal: true` network; only `127.0.0.1:2358` is published; db/redis publish nothing; only `judge0.conf` (read-only) is mounted. 63/63 static checks pass (§6). |
| 3 | Compose file: dedicated, pinned versions, healthchecks, restart policies, resource limits, internal network, env-file driven, safe `.env.example` (placeholders only) | IMPLEMENTED | `infrastructure/docker/docker-compose.judge0.yml` + `judge0.conf.example` (3 `CHANGE_ME_*` placeholders, no real credentials). Images `judge0/judge0:1.13.1`, `postgres:16.2`, `redis:7.2.4`. Healthchecks on server/db/redis; `restart: always` everywhere; resource caps on all 4 services. |
| 4 | Security: sandbox model from official docs; evaluate CPU/wall/memory/process/output/source-size limits, network, filesystem, privileges, host FS access, worker isolation; do not disable protections; mark unverified controls NOT VERIFIED | IMPLEMENTED (model documented) / NOT VERIFIED (runtime) | Sandbox model documented from the isolate docs in `docs/JUDGE0_SETUP.md` §9. Limits set (§5 of this report). Nothing was disabled to make things work. Every runtime control is marked NOT VERIFIED — no container has run. |
| 5 | Backend prep ONLY: wire `JUDGE0_BASE_URL` properly, connection-validation utility, no public endpoint, no submission model, no fake execution, no Celery; Judge0 URL never to the browser; minimal changes; keep the 49 tests passing | IMPLEMENTED | `judge0_base_url` wired + `judge0_auth_token` + `judge0_timeout_seconds` (validated positive) + `judge0_enabled` in `config.py`. `judge0_client.py` (`GET /about`, urllib only, no new dependency) and `judge0_languages.py` added. No submission code, no endpoint, no Celery. Full suite: **68/68 pass (49 pre-existing + 19 new)**. Frontend guard test enforces the no-browser rule. |
| 6 | Language allowlist: verify official IDs + runtime versions for C++17, Python 3, Java 17; documented backend allowlist; browser never submits arbitrary IDs; enforcement point documented | IMPLEMENTED | Verified against v1.13.1 `db/languages/active.rb`: C++17 → **54** (GCC 9.2.0), Python 3 → **71** (3.8.1), Java 17 → **62** (OpenJDK 13.0.1 — version gap documented). `resolve_language()` + `ALLOWED_JUDGE0_LANGUAGE_IDS` in `judge0_languages.py`; enforcement point documented in the module, in `JUDGE0_SETUP.md` §8 and in `ARCHITECTURE.md` §6. |
| 7 | Resource planning: min/recommended RAM, CPU, disk, worker concurrency, storage, local-dev limitations | IMPLEMENTED | Full table in `docs/JUDGE0_SETUP.md` §10 and §4 of this report. Headline: this VM cannot run Judge0 (~633 MiB free vs ~2 GiB minimum). |
| 8 | Testing: static checks only (YAML parse + schema sanity, env-var consistency, docs-vs-config consistency); execution NOT VERIFIED; never fabricate results; use any further Docker-free validation available and record it | IMPLEMENTED | 63-assertion static checker (`/tmp/bytevanta-3b-check.py`, not committed) — all pass. No `docker compose config` (not runnable), no containers, no test programs, no live language versions. Nothing fabricated. |
| 9 | Docs: update `ARCHITECTURE.md` + `DEVELOPMENT.md`, create `JUDGE0_SETUP.md`; no real credentials anywhere | IMPLEMENTED | `JUDGE0_SETUP.md` created (13 sections). `ARCHITECTURE.md` §5/§6 and `DEVELOPMENT.md` §1/§4/§5/§7 updated. **Correction found during this work:** the old "API → Redis/Celery → worker → Judge0" path was wrong — Judge0 manages its own Resque/Redis queue; Celery is not required for the Judge0 path. Secret scan: only the 3 `CHANGE_ME_*` placeholders exist; no real credentials anywhere in the repo. |
| 10 | Update README.md status to Stage 3B | IMPLEMENTED | Status line, stack table, repo tree, testing line and roadmap updated (Stage 3A/3B done, 3C not started). |
| 11 | Do not modify Stage 1/2/3A functionality unless an essential compatibility fix is required (justify + re-run tests) | IMPLEMENTED (one justified safety fix) | No Stage 1/2/3A functional code changed. One safety fix: `.gitignore` did not cover `infrastructure/docker/judge0.conf` — the live config that will hold real secrets. Added the ignore rule so it can never be committed. Full test suite re-run after: 68/68 pass. Frontend `tsc` + `lint` also pass (no frontend code changed). |
| 12 | Do NOT implement submission API / submission DB model / hidden-test evaluation / frontend execution integration | NOT IMPLEMENTED (by design) | None of these exist. `judge0_client.py` contains only a connection check; there is no function that sends code to Judge0 anywhere in the repo. |
| 13 | Do NOT start Stage 3C | NOT IMPLEMENTED (by design) | Not started. No submission flow, no verdicts, Run/Submit still disabled in the UI. |
| 14 | Do NOT make a git commit | NOT IMPLEMENTED (by design) | No commit made. `git status` still shows the whole repo untracked (zero commits), as before. |
| 15 | Deliverables on disk + final report stating verified vs NOT verified | IMPLEMENTED | Deliverables listed in §7. This report is the verification record. |

## 2. Sources consulted (2026-12-01)

All from the official Judge0 project — no third-party blog, no
invented value:

| Source | What it established |
| --- | --- |
| https://github.com/judge0/judge0 (master, commit `d0632cf`) | Repo layout, README, deployment docs |
| https://github.com/judge0/judge0/blob/v1.13.1/docker-compose.yml | The 4 services, images, ports, volumes, `privileged: true`, no depends_on/healthchecks upstream |
| https://github.com/judge0/judge0/blob/v1.13.1/judge0.conf | All 640 config lines; every default/limit used in §5 |
| https://github.com/judge0/judge0/blob/v1.13.1/CHANGELOG.md | v1.13.1 (2024-04-18) fixes CVE-2024-28185, CVE-2024-28189, CVE-2024-29021 in ≤ 1.13.0 — the reason nothing older may be pinned |
| https://github.com/judge0/judge0/blob/v1.13.1/Dockerfile | Base `judge0/compilers:1.4.0`, Ruby 2.7.0, `judge0` user with passwordless sudo |
| https://github.com/judge0/judge0/blob/v1.13.1/db/languages/active.rb | **Authoritative** language IDs for the pinned image (54 / 71 / 62) |
| https://ce.judge0.com/docs (official API docs, v1.13.1) | `GET /about`, `GET /workers`, `X-Auth-Token` on every request, `compiler_options` (max 512 chars), submission attributes — all re-verified live on 2026-12-01 |
| https://ce.judge0.com/about and /languages | Hosted instance runs **1.14.0** — newer than the latest release; its newer language IDs (105, 109, 91, …) must NOT be used with v1.13.1 |
| https://hub.docker.com/r/judge0/judge0/tags | `judge0/judge0:1.13.1` exists, amd64 only, ~3.30 GB, digest `sha256:6b5d6a66aa19a8e878a52ea3c6a560afc1086734d96e2885b561fd5c6018f082` |
| https://github.com/ioi/isolate (via the judge0.conf pointer) | The sandbox model: namespaces, cgroups, rlimits, no devices/setuid, loopback-only network namespace |

## 3. Docker availability

- **Docker Engine: NOT installed** in this VM (no `docker` binary).
  Verified by the parent before this stage and re-confirmed here.
- **Docker Compose: NOT installed** (same check).
- Docker was deliberately **not** installed: the brief requires
  reporting the required changes and their consequences first, and
  system installs do not survive this VM being replaced.
- `docker compose config` was **not** run and is **not claimed**.
  Validation is static only (§6).

## 4. Resource inspection (measured 2026-12-01)

| Resource | Measured | Judge0 needs | Verdict |
| --- | --- | --- | --- |
| CPUs | 4 | 2 min / 4 recommended | ✅ Enough |
| RAM total | 7.7 GiB (7934 MB) | — | — |
| RAM free | **~633 MiB** (parent check: ~672 MiB; 1271 MiB "available" incl. reclaimable cache) | ~2 GiB free minimum, 4 GiB recommended | ❌ **~1.3 GiB short of the minimum. This VM cannot run Judge0 even if Docker existed.** |
| Disk free (overlay, /home) | 7.5 GiB | ~3.6 GiB for images + volume growth | ✅ Images would fit, but tight |
| /tmp free | 493 MB (512 MB tmpfs) | — | ⚠️ Small; irrelevant to Judge0, noted because the embedded-Postgres data lived there |
| Ports | 127.0.0.1:8000 (backend), 127.0.0.1:3000 (frontend) in use at stage start | 2358 for Judge0 | ✅ No conflict — Judge0 binds 127.0.0.1:2358 only |

**VM restart during this stage:** the VM restarted mid-task
(uptime was 4 minutes at 11:27 UTC). The Stage 3A dev servers
(backend :8000, frontend :3000) stopped, and the backend's
embedded-Postgres data in `/tmp/pgserver_data` was wiped with
`/tmp`. The servers were **not** restarted: that is out of Stage 3B
scope, and restarting the backend would require recreating the
embedded database (migration + seed), which touches Stage 2 state.
Nothing in Stage 3B broke them — the restart did. Recorded here so
nobody mistakes "servers down" for a Stage 3B regression.

## 5. What was built

### 5.1 `infrastructure/docker/docker-compose.judge0.yml` (new)

Dedicated file — the Stage 1 root `docker-compose.yml` (dev
Postgres+Redis) was **not** touched.

| Service | Image (pinned) | Port | Healthcheck | Resources (cap) |
| --- | --- | --- | --- | --- |
| `server` | `judge0/judge0:1.13.1` | `127.0.0.1:2358` only | Ruby `TCPSocket` connect on 2358 | 1.0 CPU / 1 GiB |
| `workers` | `judge0/judge0:1.13.1` | none | none (no HTTP endpoint — documented) | 2.0 CPU / 2 GiB |
| `db` | `postgres:16.2` | none | `pg_isready -U judge0 -d judge0` | 0.5 CPU / 512 MiB |
| `redis` | `redis:7.2.4` | none | `redis-cli ping` with password | 0.25 CPU / 256 MiB |

All services: `restart: always`, json-file logging capped at 100M,
on the single `internal: true` network `judge0-net`. Only
`judge0-db-data` persists (Judge0's Postgres). Redis is ephemeral
by design. `privileged: true` on server + workers only — upstream's
requirement for isolate, documented as a residual risk in
`JUDGE0_SETUP.md` §9. `depends_on` with `condition:
service_healthy` for db/redis (upstream has none — documented as
a safe improvement, replacing the docs' `sleep 10`).

**Deviations from upstream, all marked `[D1]`–`[D7]` in the file:**
pinned images (no `latest`), depends_on + healthchecks, loopback-only
port, internal network, resource caps, `workers` service name kept
as in v1.13.1 (master renamed it to `worker` — the pinned release
wins).

### 5.2 `infrastructure/docker/judge0.conf.example` (new)

The official v1.13.1 `judge0.conf` (640 lines, downloaded verbatim)
with **40 BYTEVANTA overrides** applied by script — every key
verified present, none missing. The overrides that matter:

- Limits matched to the seeded problems: CPU 2 s / wall 5 s /
  memory 262144 KB (256 MB) / 1 run, with max == default so no
  submission can exceed them.
- Network: `ENABLE_NETWORK=false`, `ALLOW_ENABLE_NETWORK=false`
  (a submission can never opt back in).
- Surface reduction: command-line arguments OFF, additional files
  OFF, callbacks OFF, telemetry OFF (`JUDGE0_TELEMETRY_ENABLE=false`),
  submission delete OFF, compiler options ON but restricted to C++
  only (`ALLOWED_LANGUAGES_FOR_COMPILER_OPTIONS="C++"`).
- Auth ON: `AUTHN_HEADER=X-Auth-Token`, `AUTHN_TOKEN` placeholder.
  Upstream ships auth disabled; BYTEVANTA requires it.
- Queue: `COUNT=4` workers (upstream default 2×nproc = 8 would
  oversubscribe 4 cores), `MAX_QUEUE_SIZE=100`.
- Secrets: exactly 3 `CHANGE_ME_*` placeholders
  (`REDIS_PASSWORD`, `POSTGRES_PASSWORD`, `AUTHN_TOKEN`) — no real
  values anywhere. The live `judge0.conf` is git-ignored (§5.5).

### 5.3 Backend prep (minimal, 3 files)

| File | Change |
| --- | --- |
| `backend/app/core/config.py` | Wired `judge0_base_url` (stale "not used in Stage 1" comment replaced); added `judge0_auth_token` (`JUDGE0_AUTH_TOKEN`, default None), `judge0_timeout_seconds` (`JUDGE0_TIMEOUT_SECONDS`, default 5.0, validated positive), `judge0_enabled` property |
| `backend/app/services/judge0_client.py` (new) | `check_judge0()` — `GET {base_url}/about` with timeout via stdlib `urllib` only (no new dependency); returns `Judge0Status(reachable, base_url, version, error)`; flags version drift vs pinned 1.13.1; never logs the token; never raises for network failures. `check_judge0_from_settings()` is Stage 3C's entry point. No submission function exists. |
| `backend/app/services/judge0_languages.py` (new) | Frozen allowlist: `cpp` → 54 (GCC 9.2.0), `python` → 71 (Python 3.8.1), `java` → 62 (OpenJDK 13.0.1). `resolve_language()` raises `ValueError` for anything else — including raw ids. `ALLOWED_JUDGE0_LANGUAGE_IDS = {54, 62, 71}`. Each entry carries its version-gap notes. |

Env examples updated: `JUDGE0_AUTH_TOKEN` and
`JUDGE0_TIMEOUT_SECONDS` added to `backend/.env.example` and the
root `.env.example` (placeholders only).

### 5.4 Language findings (the honest gaps)

- **C++17 works** (GCC 9.2.0, id 54) but Stage 3C **must** send
  `compiler_options: "-std=c++17 -O2"` — GCC 9 defaults to gnu++14
  and Judge0's compile command carries no `-std` flag.
- **Python 3 is 3.8.1 only** (id 71), end-of-life Oct 2024, no
  3.10+ syntax. BYTEVANTA's template is 3.8-compatible, so it runs.
- **Java 17 does not exist in v1.13.1.** Mapped to OpenJDK 13.0.1
  (id 62); records/sealed classes/text blocks will not compile.
  Java 17 (id 91) exists only on master / hosted 1.14.0. Do not use
  master or `latest` to chase it — upgrade only when a newer CE
  release ships, and re-verify the ids then.
- Hosted-CE ids (C++ 105, Python 109/113, Java 91) are **not** in
  v1.13.1 and are rejected by the allowlist (tested).

### 5.5 The one non-Stage-3B file change (justified)

`.gitignore` did not cover `infrastructure/docker/judge0.conf`.
That file will hold three real secrets the first time Judge0 is
set up, and nothing prevented committing it. Added the ignore
rule. This is a safety fix, not a functional change; no Stage 1/2/3A
code was modified.

## 6. Testing — exact counts and outcomes

### 6.1 Backend tests — TESTED AND VERIFIED

```
cd backend && pytest
Result: exit 0 — 68 tests pass (68 dots, 0 failures)
  49 pre-existing (Stages 1–3A) + 19 new (Stage 3B)
```

The 19 new tests in `backend/tests/test_judge0.py`:

| Group | Count | What they prove |
| --- | --- | --- |
| Allowlist | 7 | Exactly 3 languages; cpp→54, python→71, java→62 with names/runtimes; hosted-CE ids 91/100/105/109/113 rejected; unknown key and raw id `"54"` raise `ValueError` |
| Settings | 3 | Defaults (URL None, token None, timeout 5.0, `judge0_enabled` False); enabled when URL set; timeout 0 rejected |
| Connection check (urllib mocked) | 8 | Pinned version 1.13.1 reported reachable; 1.14.0 flagged as drift; unconfigured / unreachable / HTTP 401 handled as status, not exceptions; auth header sent only when configured; error messages never contain the token |
| Repo guard | 1 | Frontend `src/` contains no `JUDGE0_BASE_URL`, `JUDGE0_AUTH_TOKEN`, `X-Auth-Token`, `judge0.conf` or port `2358` — the Judge0 URL cannot reach the browser |

Two real issues found and fixed while testing (both in tests, not
in product code):
1. `urllib` normalises the auth header's casing to `X-auth-token`
   — the header is sent correctly; the assertion now compares
   case-insensitively.
2. The frontend landing page legitimately says "Self-hosted Judge0
   CE" as product copy — the guard was narrowed from "the word
   Judge0" to the access details (URL, port, token, config file),
   which is the actual invariant.

Frontend checks (no frontend code changed): `npx tsc --noEmit`
exit 0, `npm run lint` exit 0.

### 6.2 Static validation — TESTED AND VERIFIED (static only)

Checker: `/tmp/bytevanta-3b-check.py` (not committed — a
throwaway validation script; the repo needs no new tooling).
It parses the Compose file with PyYAML and asserts structure:

```
ALL STATIC CHECKS PASSED — 63/63 assertions, 0 failures
```

Coverage: YAML parses; services exactly {server, workers, db,
redis}; all 4 images pinned (no `:latest`); db/redis publish no
ports; server port is exactly `127.0.0.1:2358:2358`; privileged
only on server/workers; healthchecks on server/db/redis and none
on workers (documented); depends_on healthy on db+redis for
server/workers; `restart: always` + resource limits on all 4;
no volume mounts BYTEVANTA source/secrets/`.env`; only volume is
`judge0-db-data`; network `judge0-net` is `internal: true` and all
services are on it; db/redis `env_file` is `judge0.conf`; the 3
secrets are `CHANGE_ME_*` placeholders; 16 key BYTEVANTA config
values match the expected values; every `${VAR}` in Compose
resolves (default or conf key — in fact the file has no
unresolved refs); both `.env.example` files list the new settings.

Docs-vs-config consistency was verified separately: 19 key/value
pairs (limits, network flags, queue settings) were checked to be
present with identical values in both `judge0.conf.example` and
`docs/JUDGE0_SETUP.md` §7 — 0 mismatches.

No further Docker-free validation was available: `docker compose
config` needs Docker; there is no compose-spec linter installable
here that adds anything beyond the PyYAML + assertion checks
already run. (A `pip install` of a linter was not attempted —
adding a dependency to validate a file we already assert on
would not raise confidence.)

## 7. Deliverables (files created / changed)

Created:
- `infrastructure/docker/docker-compose.judge0.yml`
- `infrastructure/docker/judge0.conf.example`
- `infrastructure/docker/README.md` (rewritten)
- `backend/app/services/judge0_client.py`
- `backend/app/services/judge0_languages.py`
- `backend/tests/test_judge0.py` (19 tests)
- `docs/JUDGE0_SETUP.md` (13 sections)
- `docs/STAGE-3B-ACCEPTANCE-REPORT.md` (this file)

Changed:
- `backend/app/core/config.py` (3 Judge0 settings + property + validator)
- `backend/.env.example`, `.env.example` (2 new vars each, placeholders)
- `docs/ARCHITECTURE.md` (§5/§6 — incl. the Celery-path correction)
- `docs/DEVELOPMENT.md` (§1, §4, §5, §7)
- `README.md` (status, stack, tree, testing, roadmap)
- `.gitignore` (judge0.conf — safety fix, §5.5)

Not changed: root `docker-compose.yml`, any Stage 1/2/3A functional
code, any frontend code. No commit made.

## 8. NOT VERIFIED — what remains unverified (read before relying on any of this)

1. **No container has started.** `docker compose up` has never
   run for this file, on any machine.
2. **No test program has been executed.** No "Hello, World" in any
   language has run through this Judge0 configuration.
3. **No language version has been observed live.** The ids and
   runtimes (GCC 9.2.0, Python 3.8.1, OpenJDK 13.0.1) come from
   the v1.13.1 seed file, not from a running instance.
4. **Healthchecks unproven.** The Ruby `TCPSocket` server check,
   `pg_isready` and `redis-cli ping` checks are syntactically
   valid YAML, but none has ever executed.
5. **Startup order unproven.** `depends_on: service_healthy` is
   the intended replacement for the docs' `sleep 10`, but the
   sequence has never been observed.
6. **Resource caps unproven.** The `deploy.resources` limits are
   Compose v2 semantics; whether they bind as expected on a real
   host is untested.
7. **The isolate sandbox has never run here.** Its protections are
   documented from the official docs, not observed. The
   `privileged: true` residual risk (§9 of the setup guide) is
   real and unmitigated by anything except "don't publish the
   port, don't run it on a sensitive host".
8. **The backend has never talked to a real Judge0.**
   `check_judge0()` is tested against mocked `urllib` only.
9. **Docker install steps (§4 of the setup guide) are transcribed
   from Docker's docs, not executed.** The ~500 MB / root-daemon /
   `docker`-group consequences are real and must be accepted by
   whoever installs it.

## 9. What Stage 3C needs (not started, not authorised)

1. A Docker host (Shivam's machine with Docker Desktop, or a
   ~2 vCPU / 4 GiB VPS, roughly $6–12/month — Judge0 is free,
   the host is not) and a first live run of §11 of the setup
   guide, verifying `/about` reports 1.13.1 and `/languages`
   contains 54, 71, 62.
2. Submission API + submission DB model + hidden-test evaluation
   + frontend Run/Submit activation, built on `resolve_language()`
   and `check_judge0_from_settings()`.
3. Decisions to make then: Java 17 labelling (the UI must not
   promise JDK 17), submission pruning in Judge0's Postgres,
   Redis-restart handling, and whether per-user authorization
   (AUTHZ_TOKEN) is needed.
4. Re-run this report's §6 checks plus a live smoke test (one
   program per language, one intentional failure, one timeout)
   before calling execution verified.
