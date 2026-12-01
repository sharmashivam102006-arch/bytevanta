# BYTEVANTA frontend

Next.js 16 (App Router) + React 19 + TypeScript (strict) + Tailwind
CSS 4 + shadcn/ui-style components + Lucide icons.

Stage 1: minimal application shell only — brand tokens, layout,
health-check card proving frontend-backend connectivity. No
problems, editor, auth or dashboard yet.

## Run

```bash
npm install
cp .env.example .env.local   # optional; defaults point at localhost:8000
npm run dev                  # http://localhost:3000
```

## Checks

```bash
npm run lint
npx tsc --noEmit
npm run build
```

## Structure

- `src/app/` — routes (`page.tsx` is the Stage 1 shell)
- `src/components/ui/` — Button, Badge, Card (shadcn-style)
- `src/components/layout/` — SiteHeader
- `src/components/shared/` — HealthStatus
- `src/lib/` — `utils.ts` (cn), `api.ts` (typed API client)
- `src/config/site.ts` — public config (`NEXT_PUBLIC_API_URL`)
- `src/hooks/` — `useHealth`
- `src/types/` — API types

See the root `README.md` and `docs/` for the full picture.
