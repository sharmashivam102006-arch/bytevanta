# infrastructure/configs

Non-secret configuration files for deployment targets (for example
reverse-proxy or hosting-provider config) live here.

- Stage 1: empty by design. Nothing here yet — do not put secrets or
  `.env` files in this folder; secrets belong in environment
  variables on the host, never in the repo.
