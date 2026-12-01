# Workers — planned, not implemented (Stage 1)

This package is a deliberate placeholder. No Celery worker, no task
queue and no code execution exist in Stage 1.

## Future role (Stage 2+)

- A Celery app (`celery_app.py`) will live here, configured from
  `REDIS_URL` in `app/core/config.py`.
- Submission jobs will be enqueued by the API (`services/`) and
  consumed by workers in this package — the API server never executes
  user code itself.
- Workers will call the self-hosted Judge0 CE API (`JUDGE0_BASE_URL`)
  and write verdicts back to PostgreSQL.
- Arbitrary user code will only ever run inside Judge0's isolated
  execution environment, never on the API server or in a worker
  process directly.

## Why a placeholder now

Creating the package (with this README) reserves the seam — imports,
config keys and the API/worker boundary — without shipping worker
code that pretends to execute anything.
