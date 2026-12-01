# infrastructure/docker

Holds Docker Compose files beyond the root `docker-compose.yml`.
The root file covers the application stack's local services only
(PostgreSQL + Redis, dev profile). Execution infrastructure is
kept separate so it is never accidentally started with the app.

## Files

- `docker-compose.judge0.yml` — **Stage 3B.** Self-hosted Judge0
  CE v1.13.1 (server + workers + its own PostgreSQL + its own
  Redis). Pinned images, loopback-only API port (127.0.0.1:2358),
  internal network, healthchecks, resource caps. See
  `docs/JUDGE0_SETUP.md` for the full guide.
- `judge0.conf.example` — **Stage 3B.** The official Judge0 CE
  v1.13.1 `judge0.conf` with 40 BYTEVANTA overrides applied
  (limits, network off, callbacks off, telemetry off, auth on).
  Copy to `judge0.conf` and replace every `CHANGE_ME_*` secret
  before first start. `judge0.conf` is git-ignored — never commit
  it. The example itself contains placeholders only, no real
  credentials.

## Usage

```bash
cd infrastructure/docker
cp judge0.conf.example judge0.conf   # then replace the CHANGE_ME_* secrets
docker compose -f docker-compose.judge0.yml up -d db redis
sleep 10
docker compose -f docker-compose.judge0.yml up -d
curl -s http://127.0.0.1:2358/about  # expect {"version":"1.13.1", ...}
docker compose -f docker-compose.judge0.yml down
```

**Not runnable in the build VM:** Docker is not installed there,
and the VM is ~1.3 GiB short of the RAM Judge0 needs. These files
are validated by static checks only (see
`docs/STAGE-3B-ACCEPTANCE-REPORT.md`). Run them on a Docker host
before relying on them.
