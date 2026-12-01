# BYTEVANTA — Judge0 CE Setup Guide

Self-hosted Judge0 Community Edition (CE) is BYTEVANTA's code-execution
engine. User-submitted code runs only inside Judge0's sandbox — never on
the API server, never in a worker process, never in the browser.

> **Status (Stage 3B, 2026-12-01): infrastructure preparation only.**
> The Compose file, configuration, backend settings, language allowlist
> and this guide exist and are statically validated. **No Judge0
> container has ever been started in this environment** — Docker is not
> installed in the build VM — so nothing in this guide's "verify"
> steps has been run. Treat every runtime claim here as
> *documented from the official sources, not observed*, until someone
> runs it on a Docker host. See §11 Known limitations.

## 1. Sources consulted (2026-12-01)

| Source | What it established |
| --- | --- |
| https://github.com/judge0/judge0 (master, commit `d0632cf`) | Repo layout, README, deployment docs |
| https://github.com/judge0/judge0/blob/v1.13.1/docker-compose.yml | The four services, images, ports, volumes, `privileged: true` |
| https://github.com/judge0/judge0/blob/v1.13.1/judge0.conf | All 640 config lines; every default and limit in §7 |
| https://github.com/judge0/judge0/blob/v1.13.1/CHANGELOG.md | v1.13.1 (2024-04-18) fixes CVE-2024-28185, CVE-2024-28189, CVE-2024-29021 in ≤ 1.13.0 |
| https://github.com/judge0/judge0/blob/v1.13.1/Dockerfile | Base image `judge0/compilers:1.4.0`, Ruby 2.7.0, `judge0` user with passwordless sudo |
| https://github.com/judge0/judge0/blob/v1.13.1/db/languages/active.rb | **Authoritative** language IDs for the pinned image (§8) |
| https://ce.judge0.com/about and /languages | Hosted instance runs **1.14.0** (newer than the latest release) — its newer language IDs must NOT be used with v1.13.1 |
| https://hub.docker.com/r/judge0/judge0/tags | `judge0/judge0:1.13.1` exists, amd64 only, ~3.30 GB, digest `sha256:6b5d6a66…f082` |
| https://github.com/ioi/isolate (README + man page, via judge0.conf pointer) | The sandbox model in §9 |

**Pinned version: Judge0 CE v1.13.1.** It is the latest official release
(2024-04-18). Do not pin `latest` and do not run master — master is
unreleased and its language IDs differ (e.g. Java 17 exists only there).

## 2. Architecture

```
Browser ──► Next.js frontend ──► FastAPI backend ──► Judge0 server (Rails, :2358)
                                                              │
                                               ┌──────────────┴──────────────┐
                                               │  internal network         │
                                               │  judge0-net (no internet) │
                                               ▼                           ▼
                                        Judge0 workers ──► isolate sandbox per run
                                        (Resque, COUNT=4)      (namespaces + cgroups)
                                               │                           │
                                               ▼                           ▼
                                        Judge0 Redis              Judge0 PostgreSQL
                                        (queue, ephemeral)        (submissions, volume)
```

Key facts:

- Judge0 has **its own PostgreSQL and its own Redis**, on its own
  internal network, with their own volume. They are completely separate
  from BYTEVANTA's app database (`bytevanta`) and app Redis. The
  official docs do not support sharing, and sharing would let a
  sandbox escape affect the app's data — so BYTEVANTA does not share.
- Judge0 manages its **own queue** (Resque workers pulling from its
  Redis). The BYTEVANTA backend calls the Judge0 REST API; it does
  **not** need Celery to talk to Judge0. (Celery may still be used
  later for BYTEVANTA-side async work such as polling submission
  results — see `docs/ARCHITECTURE.md` §5.)
- The four services in `infrastructure/docker/docker-compose.judge0.yml`:

| Service | Image (pinned) | Role | Published port |
| --- | --- | --- | --- |
| `server` | `judge0/judge0:1.13.1` | Rails API + docs | `127.0.0.1:2358` only |
| `workers` | `judge0/judge0:1.13.1` | Resque workers (`./scripts/workers`) | none |
| `db` | `postgres:16.2` | Judge0's own database | none |
| `redis` | `redis:7.2.4` | Judge0's job queue | none |

- Only `judge0-db-data` persists. Redis is ephemeral by design:
  in-flight submissions are lost if Redis restarts; Stage 3C must
  handle that (re-submit or report an error), not pretend it cannot
  happen.
- The only file mounted into any container is `judge0.conf`
  (read-only). No BYTEVANTA source, secrets or app directories are
  mounted into execution containers.

## 3. Prerequisites

- **Linux only.** Judge0 v1.13.1 is tested on Linux; the release
  notes recommend Ubuntu 22.04 and require the GRUB flag
  `systemd.unified_cgroup_hierarchy=0` (isolate's cgroup mode).
  The v1.13.0 notes also mention macOS; there is no Windows support.
  On Windows, run it in WSL2 / Docker Desktop (see §4) or on a
  Linux VPS.
- **Docker Engine + Docker Compose v2** (see §4 for install steps
  and consequences).
- **Resources** (see §10 for the full table): minimum ~2 GiB free
  RAM, 4 GiB recommended; ~3.6 GiB disk for the images
  (Judge0 ~3.3 GiB + Postgres ~200 MB + Redis ~40 MB); 4 CPUs for
  the default 4 workers.
- The BYTEVANTA backend and frontend are **not** part of this
  Compose file — they run separately (see `docs/DEVELOPMENT.md` §3).

## 4. Installing Docker (and what it costs)

Docker is **not** installed in the BYTEVANTA build VM, and installing
it there is deliberately out of scope for Stage 3B (the brief
requires reporting the change first; system installs do not survive
a VM replacement anyway). Install it on the machine that will
actually run Judge0.

**On Ubuntu/Debian (the documented route):**

```bash
# Add Docker's official apt repository, then install (~500 MB):
sudo apt-get update
sudo apt-get install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
  https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo usermod -aG docker "$USER"   # log out and back in for this to apply
```

**Consequences — read before installing:**

- Needs `sudo`/root. The Docker daemon runs as root, and anyone in
  the `docker` group can effectively become root on that host
  (a container can mount the host filesystem). Only add trusted
  users to that group.
- ~500 MB of packages, plus ~3.6 GiB of Judge0 images on first pull.
- A system install does not survive this VM being replaced — it must
  be re-installed on the new machine. That is why Stage 3B prepares
  configuration, not a running installation.

**On Shivam's Windows machine:** Docker Desktop with the WSL2
backend (reserves roughly 1–2 GiB RAM for the VM). Judge0 itself is
free/open-source, but the host is not free if it is rented.

**On a small Linux VPS** (the realistic option for a public demo):
~2 vCPU / 4 GiB RAM, roughly $6–12/month depending on provider.
Judge0 is free; the server it runs on is not.

## 5. First-time setup

```bash
cd infrastructure/docker

# 1. Create the real config from the example. judge0.conf is
#    git-ignored — NEVER commit it.
cp judge0.conf.example judge0.conf

# 2. Replace EVERY CHANGE_ME_* value with a long random secret.
#    All three must be different, 32+ characters each:
openssl rand -hex 32   # run three times; paste the outputs in
#    REDIS_PASSWORD, POSTGRES_PASSWORD and AUTHN_TOKEN.
#    Then copy the AUTHN_TOKEN value into the backend's .env as
#    JUDGE0_AUTH_TOKEN (see §6).

# 3. Start the database and queue first, then the app:
docker compose -f docker-compose.judge0.yml up -d db redis
sleep 10
docker compose -f docker-compose.judge0.yml up -d
sleep 5
```

## 6. Backend configuration

In `backend/.env` (placeholders live in `backend/.env.example`):

| Variable | Example | Notes |
| --- | --- | --- |
| `JUDGE0_BASE_URL` | `http://127.0.0.1:2358` | Leave empty until Judge0 runs; the backend then reports Judge0 as unavailable instead of pretending otherwise |
| `JUDGE0_AUTH_TOKEN` | *(the AUTHN_TOKEN from judge0.conf)* | Must match exactly. Sent as the `X-Auth-Token` header. Never commit a real value |
| `JUDGE0_TIMEOUT_SECONDS` | `5` (default) | Socket timeout for reaching the API — not a per-submission limit |

**The Judge0 URL must never be sent to the browser.** There is no
`NEXT_PUBLIC_JUDGE0_*` variable, and `backend/tests/test_judge0.py`
fails the build if the frontend ever contains the Judge0 URL, its
port (2358), its config file or its auth header name.

The backend prep shipped in Stage 3B:

- `backend/app/core/config.py` — `judge0_base_url`,
  `judge0_auth_token`, `judge0_timeout_seconds` (validated positive),
  `judge0_enabled` property.
- `backend/app/services/judge0_client.py` — `check_judge0()`:
  `GET {base_url}/about` with a timeout, returns reachable / version /
  error, never logs the token, flags version drift against the pinned
  1.13.1. `check_judge0_from_settings()` is Stage 3C's entry point.
  Uses only `urllib` — no new dependency.
- `backend/app/services/judge0_languages.py` — the allowlist (§8).

## 7. Judge0 configuration (`judge0.conf`)

`infrastructure/docker/judge0.conf.example` is the official v1.13.1
`judge0.conf` with 40 BYTEVANTA overrides applied (all keys verified
present, none missing — see the acceptance report). The important
ones:

**Execution limits** — chosen to match the seeded BYTEVANTA problems
(max 2 s / 256 MB per problem in the seed data):

| Key | BYTEVANTA value | Upstream default | Why |
| --- | --- | --- | --- |
| `CPU_TIME_LIMIT` / `MAX_CPU_TIME_LIMIT` | 2 s / 2 s | 5 s / 15 s | No submission may exceed the 2 s problem limit |
| `CPU_EXTRA_TIME` / `MAX_CPU_EXTRA_TIME` | 1 s / 1 s | 1 s / 5 s | Grace for process startup, capped |
| `WALL_TIME_LIMIT` / `MAX_WALL_TIME_LIMIT` | 5 s / 5 s | 10 s / 20 s | Wall clock caps a runaway even if CPU is idle |
| `MEMORY_LIMIT` / `MAX_MEMORY_LIMIT` | 262144 KB (256 MB) / same | 128000 KB / 512000 KB | Matches the 256 MB problem limit |
| `STACK_LIMIT` / `MAX_STACK_LIMIT` | 64000 KB / 128000 KB | 64000 KB / 128000 KB | Unchanged |
| `MAX_PROCESSES_AND_OR_THREADS` | 60 / 60 | 60 / 120 | No forkbomb headroom |
| `MAX_FILE_SIZE` / `MAX_MAX_FILE_SIZE` | 1024 KB / 1024 KB | 1024 KB / 4096 KB | Output files capped |
| `MAX_EXTRACT_SIZE` | 10240 KB | 10240 KB | Unchanged |
| `NUMBER_OF_RUNS` / `MAX_NUMBER_OF_RUNS` | 1 / 1 | 1 / 20 | One run per submission — deterministic verdicts |
| `REDIRECT_STDERR_TO_STDOUT` | false | false | stderr stays separate (Stage 3C shows it separately) |

**Network and surface reduction:**

| Key | BYTEVANTA value | Upstream default | Why |
| --- | --- | --- | --- |
| `ENABLE_NETWORK` / `ALLOW_ENABLE_NETWORK` | false / false | false / true | No submission can ever enable networking |
| `ENABLE_COMMAND_LINE_ARGUMENTS` | false | true | No smuggling flags past the compile command |
| `ENABLE_ADDITIONAL_FILES` | false | true | No extra files into the sandbox |
| `ENABLE_COMPILER_OPTIONS` | true | true | Required — C++ needs `-std=c++17` (§8) |
| `ALLOWED_LANGUAGES_FOR_COMPILER_OPTIONS` | `C++` | *(all)* | Only C++ may receive compiler options |
| `ENABLE_CALLBACKS` | false | false | No outbound webhooks from Judge0 |
| `ENABLE_SUBMISSION_DELETE` | false | false | Submissions are evidence; do not delete via API |
| `ENABLE_BATCHED_SUBMISSIONS` | true | true | Stage 3C can submit a problem's test cases as one batch |
| `MAX_SUBMISSION_BATCH_SIZE` | 20 | 20 | Covers the largest seeded problem's test cases |
| `ENABLE_WAIT_RESULT` | true | true | Synchronous wait for Run (with the 5 s wall limit) |
| `SUBMISSION_CACHE_DURATION` | 1 s | 1 s | Identical re-submissions re-execute after 1 s |
| `USE_DOCS_AS_HOMEPAGE` | false | false | No docs landing page on the API root |
| `JUDGE0_TELEMETRY_ENABLE` | false | *(enabled)* | No usage data leaves the host |
| `INTERVAL` / `COUNT` | 0.1 s / 4 | 0.1 s / 2×nproc | 4 workers (see §10) |
| `MAX_QUEUE_SIZE` | 100 | 100 | Back-pressure: the queue refuses more than 100 |
| `RAILS_ENV` | production | production | — |

**Authentication (upstream ships it OFF — BYTEVANTA turns it ON):**

| Key | Value | Notes |
| --- | --- | --- |
| `AUTHN_HEADER` | `X-Auth-Token` | Upstream default |
| `AUTHN_TOKEN` | `CHANGE_ME_…` (replace!) | No default upstream — must be set; mirrors to `JUDGE0_AUTH_TOKEN` in the backend |
| `AUTHZ_HEADER` / `AUTHZ_TOKEN` | *(empty)* | Per-user authorization left disabled in Stage 3B; the backend is the only caller, and it authenticates with the single token |
| `ALLOW_ORIGIN` | *(blank = all origins)* | Irrelevant in practice: the API is loopback-only and the browser never calls it |

## 8. Languages — versions and IDs (Judge0 CE v1.13.1)

Authoritative source: `db/languages/active.rb` at tag `v1.13.1`.
Active IDs in v1.13.1 are 43–89 only.

| BYTEVANTA language | Judge0 id | Judge0 name | Runtime | Status |
| --- | --- | --- | --- | --- |
| C++17 (`cpp`) | **54** | C++ (GCC 9.2.0) | GCC 9.2.0 | ✅ Works, with one requirement: Stage 3C **must** send `compiler_options: "-std=c++17 -O2"` — GCC 9 defaults to gnu++14 and Judge0's compile command has no `-std` flag by default |
| Python 3 (`python`) | **71** | Python (3.8.1) | Python 3.8.1 | ⚠️ Only Python 3 in v1.13.1; 3.8 reached end-of-life Oct 2024, no 3.10+ syntax (`match`, `X \| Y`). BYTEVANTA's template is 3.8-compatible, so it runs as-is |
| Java 17 (`java`) | **62** | Java (OpenJDK 13.0.1) | OpenJDK 13.0.1 | ⚠️ **Version gap:** v1.13.1 has no JDK 17 — not even Extra CE 1.13.1 (Java 14, id 4). Java 17 (id 91, JDK 17.0.6) exists only on master / the hosted 1.14.0 instance. BYTEVANTA's template (Scanner, System.out) runs on JDK 13, but records, sealed classes, text blocks and pattern matching will NOT compile. Do not label results "Java 17" |

The allowlist lives in `backend/app/services/judge0_languages.py`
(`ALLOWLIST`, `resolve_language()`, `ALLOWED_JUDGE0_LANGUAGE_IDS`).
**Enforcement point for Stage 3C:** the browser sends only
BYTEVANTA's key (`cpp` / `python` / `java`); the server resolves it
through `resolve_language()` and submits only the returned id.
A raw `language_id` from the client must be rejected — otherwise
anyone could execute code in any of Judge0's 60+ languages,
including ones BYTEVANTA never reviewed. The IDs on the hosted
`ce.judge0.com` (C++ GCC 14.1.0 id 105, Python 3.13.2 id 109,
Java JDK 17.0.6 id 91, …) are **not** in v1.13.1 and must not be
used until BYTEVANTA upgrades its pinned version.

## 9. Security model

**How isolate sandboxes a run** (from the isolate docs, via the
`judge0.conf` pointer — read 2026-12-01):

- Each submission runs in its own Linux **namespace** sandbox:
  a private filesystem namespace (only the requested subtrees,
  read-only by default, no devices, no setuid binaries), its own
  network namespace with loopback only, and its own process space.
- **cgroups** enforce the CPU / memory limits; **rlimits** enforce
  CPU time, wall time, stack, file size and process count.
- Core dumps are off by default; the environment is passed only by
  explicit rules; all file descriptors except 0/1/2 are closed.
- Network is disabled for submissions (`ENABLE_NETWORK=false` and
  `ALLOW_ENABLE_NETWORK=false` — a submission cannot opt back in).

**What protects the host, and what does not:**

| Control | State | Notes |
| --- | --- | --- |
| isolate sandbox (namespaces + cgroups + rlimits) | ✅ Configured | The real isolation layer |
| CPU / wall / memory / process / file limits | ✅ Set (§7) | Enforced by isolate per run |
| Network disabled for submissions | ✅ `false` + cannot be re-enabled | Also enforced by the internal Docker network |
| Judge0 API loopback-only (`127.0.0.1:2358`) | ✅ Compose | Only the local backend can reach it |
| Auth token on every API call | ✅ Configured | Upstream default is auth OFF — do not leave it off |
| Internal Docker network (`internal: true`) | ✅ Compose | Containers cannot reach the internet at all |
| Judge0 DB / Redis not published | ✅ Compose | Reachable only inside the network |
| No BYTEVANTA source/secrets mounted | ✅ Compose | Only `judge0.conf` (read-only) is mounted |
| `privileged: true` on server + workers | ⚠️ **Residual risk** | Upstream requirement — isolate needs privileges for namespaces/cgroups. A privileged container is a weaker boundary than an unprivileged one; that is exactly why isolate, not the container, is the isolation layer. Never run Judge0 on a host holding unrelated sensitive data, and never publish its port |
| Passwordless sudo for user `judge0` inside the image | ⚠️ Upstream image fact | `judge0 ALL=(ALL) NOPASSWD: ALL` is baked into the official image (Dockerfile, v1.13.1). Another reason the container boundary is not the trust boundary |
| Image provenance | ⚠️ Pinned + digest recorded | `judge0/judge0:1.13.1` digest `sha256:6b5d6a66…f082` (Docker Hub, 2026-12-01). The image is ~3.3 GB of compilers — audit what you run |
| Per-user authorization (AUTHZ_TOKEN) | ❌ Not set in Stage 3B | Only the backend calls Judge0, with one token. Fine for Stage 3C; revisit if Judge0 is ever called from more than one service |

**Rules that must never be broken to "make it work":** do not
disable isolate, do not raise limits to hide a slow solution, do
not expose port 2358 publicly, do not run Judge0 without
`AUTHN_TOKEN`, do not mount host directories into the workers.
If a submission fails under these limits, the limit or the code is
wrong — not the sandbox.

## 10. Resources

| Item | Minimum | Recommended | Notes |
| --- | --- | --- | --- |
| RAM (free, for Judge0 alone) | ~2 GiB | 4 GiB | Compose caps: server 1 GiB, workers 2 GiB, db 512 MiB, redis 256 MiB (total cap 3.75 GiB) |
| CPU | 2 cores | 4 cores | `COUNT=4` workers; upstream default is 2×nproc, which would oversubscribe a 4-core host, so BYTEVANTA pins 4 |
| Disk (images) | ~3.6 GiB | ~5 GiB | Judge0 ~3.3 GiB, Postgres ~200 MB, Redis ~40 MB, plus the `judge0-db-data` volume as submissions accumulate |
| Disk (submissions) | small | — | Submission records live in Judge0's Postgres; old rows should be pruned in Stage 3C, not kept forever |

**Local-dev limitation (this VM, measured 2026-12-01):** 4 CPUs,
7.7 GiB RAM total but only ~672 MiB available (7.1 GiB used), 7.4 GiB
free on the overlay filesystem, /tmp only 406 MB free. **This VM
cannot run Judge0 even if Docker were installed** — it is ~1.3 GiB
short of the 2 GiB minimum before a single submission runs. That is
a hard local-dev limitation, not a configuration problem: Judge0
must be run on Shivam's own machine or a small VPS (§4). The overlay
has room for the ~3.6 GiB of images, but RAM is the blocker.

**Worker concurrency:** `COUNT=4` means four submissions execute
in parallel; the fifth waits in the Redis queue (`MAX_QUEUE_SIZE=100`).
Four is the maximum sensible on a 4-core host — more workers would
just contend for the same cores and make timing less predictable.

## 11. Startup, shutdown and health checks

```bash
cd infrastructure/docker

# Start (db + redis first, then server + workers)
docker compose -f docker-compose.judge0.yml up -d db redis
sleep 10
docker compose -f docker-compose.judge0.yml up -d
sleep 5

# Health — expect {"version":"1.13.1", ...}
curl -s http://127.0.0.1:2358/about
# With AUTHN_TOKEN set, add the header:
curl -s -H "X-Auth-Token: <your token>" http://127.0.0.1:2358/about

# Languages the pinned image actually offers (check 54, 71, 62):
curl -s -H "X-Auth-Token: <your token>" http://127.0.0.1:2358/languages

# Workers alive?
curl -s -H "X-Auth-Token: <your token>" http://127.0.0.1:2358/workers

# Container health (Compose healthchecks: db pg_isready, redis
# redis-cli ping, server TCP connect on 2358):
docker compose -f docker-compose.judge0.yml ps

# Logs
docker compose -f docker-compose.judge0.yml logs -f server
docker compose -f docker-compose.judge0.yml logs -f workers

# Stop (keeps the judge0-db-data volume)
docker compose -f docker-compose.judge0.yml down

# Stop AND delete Judge0's database (all submission history gone):
docker compose -f docker-compose.judge0.yml down -v
```

**Backend-side check (no Docker needed):**

```python
from app.core.config import get_settings
from app.services.judge0_client import check_judge0_from_settings

status = check_judge0_from_settings(get_settings())
# Judge0Status(reachable=True, version="1.13.1", error=None)
# or reachable=False with a plain-English error — never an exception.
```

## 12. Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `curl …/about` → connection refused | Server not up yet, or port bound elsewhere | `docker compose … ps` and `logs server`; the server healthcheck needs up to ~30 s after start |
| `401` from `/about` | `AUTHN_TOKEN` set in judge0.conf but the request has no (or a wrong) `X-Auth-Token` header | Copy the token from judge0.conf into the header / backend `JUDGE0_AUTH_TOKEN` |
| `db` unhealthy / `pg_isready` failing | `POSTGRES_PASSWORD` mismatch, or the volume holds an old cluster | Check `logs db`; if the password was changed after first start, `down -v` and re-create (data loss — see §11) |
| `redis` unhealthy | `REDIS_PASSWORD` mismatch | Same check as above; the password is passed via `env_file: judge0.conf` |
| Workers idle, submissions stuck in queue | `COUNT` workers not running, or Redis unreachable | `logs workers`; `curl …/workers` should list the workers |
| `isolate: Operation not permitted` in worker logs | Missing privileges or cgroup v2 without the GRUB flag | Confirm `privileged: true` is in the Compose file and `systemd.unified_cgroup_hierarchy=0` is in GRUB on Ubuntu 22.04 (see §3) |
| Submission returns the wrong language version | Wrong Judge0 version running | `curl …/about` — it must say `1.13.1`. If it says 1.14.0, a different (hosted/master) instance is being called, not this Compose stack |
| Java 17 code fails to compile | Expected — see §8 | The template runs on JDK 13; records/text blocks will not compile until Judge0 is upgraded to a release with JDK 17 |

## 13. Known limitations

- **Execution not verified.** No container has been started, no test
  program has been run, no language version has been observed live.
  Everything runtime in this guide is from the official docs.
- **No submission flow exists yet.** Stage 3B prepares
  infrastructure only. Submission API, submission DB model,
  hidden-test evaluation and frontend Run/Submit are Stage 3C —
  not started, not authorised.
- **Java 17 gap** (§8): OpenJDK 13 only, until a newer Judge0 CE
  release ships JDK 17.
- **Python 3.8.1 only** (§8): end-of-life, no 3.10+ syntax.
- **C++ needs `-std=c++17 -O2`** on every submission (§8).
- **Redis is ephemeral** (§2): in-flight submissions are lost on
  a Redis restart.
- **No per-user authorization** on Judge0 itself (§9): the backend
  is the only caller; that is the trust model.
- **No submission pruning:** Judge0 keeps every submission in its
  Postgres until Stage 3C adds cleanup.
- **Upgrades:** when a Judge0 CE release newer than 1.13.1 ships,
  re-verify the language IDs in `db/languages/active.rb`, update
  the pinned tag and digest, update `judge0_languages.py` and the
  allowlist tests, and re-run the static checks. Do not upgrade to
  `latest` or master.
