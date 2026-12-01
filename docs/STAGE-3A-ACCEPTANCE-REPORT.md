# BYTEVANTA — Stage 3A Acceptance Report

**Stage:** 3A — Monaco Code Editor & Problem-Solving Workspace
**Date:** 1 December 2026
**Verdict: PASS** — all 15 brief items addressed; the workspace is
implemented and verified in a headless browser against the live
frontend and backend. No Stage 3B work was started.

**Status key used in this report:**
- **[IMPLEMENTED]** — built in Stage 3A.
- **[TESTED ✓]** — built and verified by an executed test or live check
  (command and result recorded in this report).
- **[NOT VERIFIED]** — implemented but not verified in this environment;
  the exact gap is stated.
- **[NOT IMPLEMENTED]** — out of scope for Stage 3A, deliberately not built.
- **[DEFERRED]** — deliberately left for a future stage; not a defect.

**Repo state:** `~/workspace/bytevanta/`, git initialised, **zero commits**
— Shivam commits/pushes himself, per his pattern. Nothing was committed
during Stage 3A. No backend changes were made in Stage 3A.

---

## 1. Summary of implementation

Stage 3A adds a real code editor to the existing problem detail page.
`/problems/[slug]` is now a two-panel solving workspace: the problem
statement on the left, a Monaco editor on the right. There is still
**no code execution** — Run and Submit are disabled with an honest
message, and no execution API, verdict, or simulated output exists
anywhere in the codebase.

- **[TESTED ✓] 3A-1 — Monaco, installed and loaded locally.**
  `@monaco-editor/react` 4.7.0 + `monaco-editor` 0.58.0 (official
  open-source packages, no paid editor or API). Loaded client-side
  only via `next/dynamic(..., { ssr: false })` in a Client Component,
  per the Next 16 lazy-loading guide read from the bundled docs
  (`node_modules/next/dist/docs/01-app/02-guides/lazy-loading.md`).
  All Monaco assets are bundled from `node_modules` — no CDN.
- **[TESTED ✓] 3A-2 — Workspace in the existing route.** No new route,
  no duplicated problem data: `frontend/src/app/problems/[slug]/page.tsx`
  reuses the existing `getProblem` API and renders
  `SolvingWorkspace` with the fetched `ProblemDetail`.
- **[TESTED ✓] 3A-3 — Three languages, drafts preserved.** C++17
  (`cpp`), Python 3 (`python`), Java 17 (`java`). Switching language
  switches highlighting and the shown code; each language keeps its
  own draft, and switching back restores it.
- **[TESTED ✓] 3A-4 — Starter templates in one module.**
  `frontend/src/lib/starter-templates.ts`: generic stdin/stdout
  templates per language, plus a problem-specific comment header
  generated from the problem's own title and input/output format as
  returned by the API — no invented input formats. C++17 uses
  `<bits/stdc++.h>`, `using namespace std`, `int main()` reading
  stdin and printing stdout; Python 3 uses `sys.stdin` with a
  `solve()` + `if __name__ == "__main__":` structure; Java 17 uses a
  `Main` class with `main` reading stdin and printing stdout.
- **[TESTED ✓] 3A-5 — Editor controls.** Language select, font-size
  adjustment (14px default), reset with confirmation, expand/restore
  layout, theme (Dark default; Light and High Contrast also offered),
  tab size 4, line numbers on, minimap off, automatic layout on,
  word wrap off by default, smooth scrolling on.
- **[TESTED ✓] 3A-6 — Custom input panel.** Multiline textarea below
  the editor with a Clear control; preserved while interacting with
  the editor and across language switches.
- **[TESTED ✓] 3A-7 — Run + Submit disabled.** Both buttons are
  `disabled`, with the honest explanation "Code execution will be
  available in a future BYTEVANTA update." They trigger nothing.
- **[TESTED ✓] 3A-8 — Output panel, honest empty state.** Program
  output / compilation errors / execution status areas are all empty
  with the same honest message. No output is fabricated.
- **[TESTED ✓] 3A-9 — Responsive.** Two-panel on desktop, adapted
  proportions on tablet, stacked vertically on mobile. Zero
  horizontal overflow at 360 / 390 / 768 / 1024 / 1440px in the
  headless-browser check.
- **[TESTED ✓] 3A-10 — State and draft persistence.** Selected
  language, per-language code, custom input, and editor settings in
  clean React state (no new state-management dependency). Drafts
  persist in localStorage, scoped by user + problem slug + language
  (`bytevanta:workspace-draft:v1:<username-or-guest>:<slug>:<lang>`);
  settings under `bytevanta:editor-settings:v1`, custom input under
  `bytevanta:workspace-input:v1:...`. Auth tokens are never stored
  in localStorage/sessionStorage.
- **[TESTED ✓] 3A-11 — Engineering.** Strict TypeScript, the workspace
  split into ten focused components (see §2), editor config separate
  from presentation (`src/lib/workspace.ts`), labels on all
  buttons/selects/textareas, loading / failure / empty states, no
  change to auth behaviour or API integration, **no backend changes**.

---

## 2. Files changed

New (Stage 3A):

| File | Lines | Purpose |
| --- | --- | --- |
| `frontend/src/lib/workspace.ts` | 100 | Language/theme constants, editor settings type + defaults, draft storage keys |
| `frontend/src/lib/starter-templates.ts` | 113 | Per-language stdin/stdout templates + problem-specific header |
| `frontend/src/hooks/use-code-drafts.ts` | 209 | Per-language drafts, custom input, settings; localStorage read/write |
| `frontend/src/components/workspace/solving-workspace.tsx` | 132 | Workspace composition + layout state (language, expand, reset) |
| `frontend/src/components/workspace/problem-description.tsx` | 139 | Left panel: title, badge, topics, description, I/O format, constraints, samples, hints |
| `frontend/src/components/workspace/code-editor.tsx` | 39 | Single Monaco instance wrapper |
| `frontend/src/components/workspace/monaco-editor-inner.tsx` | 158 | Dynamic Monaco import, loader/worker config, loading + failure states, options |
| `frontend/src/components/workspace/language-selector.tsx` | 46 | Language `<select>` |
| `frontend/src/components/workspace/editor-toolbar.tsx` | 223 | Font size, theme, word wrap, tab size, reset (with confirmation), expand/restore |
| `frontend/src/components/workspace/custom-input-panel.tsx` | 56 | Custom input textarea + Clear |
| `frontend/src/components/workspace/output-panel.tsx` | 53 | Honest empty-state output panel |
| `frontend/src/components/workspace/run-submit-bar.tsx` | 35 | Disabled Run/Submit + honest notice |
| `frontend/src/components/workspace/editor-loading-state.tsx` | 19 | Loading skeleton |

Changed:

| File | Change |
| --- | --- |
| `frontend/src/app/problems/[slug]/page.tsx` | Rewritten to render the workspace; loading / not-found / error states preserved |
| `frontend/src/components/layout/site-header.tsx` | Tighter mobile padding/gaps (see §4, 360px fix) |
| `frontend/src/app/layout.tsx` | Footer note updated to Stage 3A |
| `frontend/package.json` / `package-lock.json` | `@monaco-editor/react` 4.7.0, `monaco-editor` 0.58.0 |
| `README.md`, `docs/ARCHITECTURE.md` | Status updated to Stage 3A (editor live, execution still future) |

Unchanged: everything under `backend/` (zero backend changes);
auth context, API client, problem list page, seed data, migrations.

---

## 3. Brief items 1–11 — verdicts

### 1. Monaco install + dynamic loading — [TESTED ✓]

`npm install @monaco-editor/react@4.7.0 monaco-editor@0.58.0`.
`MonacoEditorInner` loads the editor with
`next/dynamic(() => import("./monaco-editor-inner"), { ssr: false })`
inside a Client Component. Professional loading skeleton while the
module loads; a failure state (with a Retry button) if Monaco fails
to initialise. Exactly one editor instance per problem page
(`CodeEditor` is mounted once by `SolvingWorkspace`). Strict TS
throughout; `npx tsc --noEmit` passes (see §5).

Two real Monaco integration bugs were found and fixed during Stage 3A:

- **Loader config must run at module scope.** `loader.config({ monaco })`
  inside a `useEffect` ran after `<Editor>` had already called
  `loader.init()`, so Monaco fell back to injecting the CDN loader
  script, which fails when the CDN is unreachable ("Monaco
  initialization: error: [object Event]" and the failure UI). Moved
  to module scope in `monaco-editor-inner.tsx`.
- **Monaco 0.58 worker loading under Turbopack.** The default blob
  worker imports the bundled worker main with a `#label` fragment,
  which a blob worker cannot resolve ("Failed to load worker script
  for label: editorWorkerService", uncaught). Fixed with
  `globalThis.MonacoEnvironment.getWorker()` returning
  `new Worker(new URL("../../../node_modules/monaco-editor/esm/vs/editor/editor.worker.js", import.meta.url), { type: "module" })`.
  The path must be relative — Turbopack rejects a bare package
  specifier in `new URL()`. Only the editor worker is needed;
  C++/Python/Java highlighting uses main-thread tokenizers.

### 2. Workspace in `/problems/[slug]` — [TESTED ✓]

No new route. The page fetches the problem with the existing
`getProblem` API and renders `SolvingWorkspace`. Left panel reuses
the existing problem display (title, difficulty badge, topic tags,
description, input/output format, constraints, sample cases, hints).
Right panel: language selector, Monaco editor, editor controls,
custom input panel, output panel, Run + Submit bar. BYTEVANTA
tokens throughout (`#090B10` / `#11151D` / `#171D28` / `#8B5CF6` /
`#38BDF8` / `#F8FAFC` / `#94A3B8` / `#252C38`, in `globals.css`).
Verified in the headless browser: problem title and difficulty
badge render, Monaco mounts (`.view-lines` present).

### 3. Languages + draft preservation — [TESTED ✓]

C++17, Python 3, Java 17. Verified in the browser: switching to
Python loads the full Python template (`def solve() -> None:` at
line 13 of the template); switching to Java loads the Java template;
switching back restores the previously edited Python draft,
including a typed comment (`# my python note`), and switching back
to C++ restores the C++ draft. Drafts live in `use-code-drafts.ts`
state, keyed by language; a language with no draft yet gets its
starter template. Code is never silently discarded — reset is the
only destructive action and it asks first (see item 5).

### 4. Starter templates — [TESTED ✓]

All templates live in `frontend/src/lib/starter-templates.ts`, not
in components. Each is a valid stdin/stdout program. The header
comment is generated from the problem's own API data (title,
`input_format`, `output_format`) — verified against the seeded
"Sum of Two (indices)" problem, whose formats match the seed data
in `backend/app/db/seed_data.py`. No input format was invented.

### 5. Editor controls — [TESTED ✓] except splitter — [NOT IMPLEMENTED]

Verified in the browser: font size increases 14px → 15px via the
control; theme switches to Light; expand hides the description
panel and restore brings it back; reset is disabled until the code
differs from the template, then asks for confirmation — Cancel
keeps the edited code, Confirm restores the starter template.
Options in code (`monaco-editor-inner.tsx`): `fontSize` 14 default,
`tabSize: 4`, `lineNumbers: "on"`, `minimap: { enabled: false }`,
`automaticLayout: true`, `wordWrap: "off"` by default,
`smoothScrolling: true`. **Adjustable panel proportions were not
implemented:** no draggable splitter and no CSS resize handle.
The brief marked this nice-to-have ("do not let it destabilise the
build"), so it is recorded as [NOT IMPLEMENTED] / deferred, not as
a defect. The expand/restore toggle covers the main use case
(full-width editor).

### 6. Custom input panel — [TESTED ✓]

Multiline textarea below the editor, with a Clear control. Verified
in the browser: multiline text is accepted and Clear empties it.
The input is preserved while typing in the editor and across
language switches (it is not tied to a language draft).

### 7. Run + Submit disabled — [TESTED ✓]

Both buttons are `disabled` in the DOM and trigger nothing. The
bar shows: "Code execution will be available in a future BYTEVANTA
update." No code is executed in the browser or in FastAPI; no
execution API, submission model, verdict, runtime/memory stat, or
mock result was created. Verified in the browser: the buttons are
disabled, and clicking them does nothing.

### 8. Output panel — honest empty state — [TESTED ✓]

The output panel renders empty Program output / Compilation errors
/ Execution status areas with the same honest message ("Code
execution will be available in a future BYTEVANTA update."). No
output is fabricated. Verified in the browser.

### 9. Responsive — [TESTED ✓]

Desktop two-panel; tablet adapted proportions; mobile stacked
vertically. Headless-browser overflow check
(`document.documentElement.scrollWidth - clientWidth`, after the
editor mounted): **0px at 1440, 1024, 768, 390 and 360px**.
Screenshots: `/tmp/bytevanta-3a-1440.png`,
`/tmp/bytevanta-3a-390.png`.

One pre-existing defect was found and fixed: at 360px the site
header overflowed by 24px — the problem LIST page (a Stage 2
surface, untouched by Stage 3A) overflowed by exactly the same
24px, proving it was not a workspace defect. Fixed by tightening
the header's mobile padding/gaps (`px-4` / `gap-1` below `sm`,
tighter Login/Register button padding on mobile) in
`site-header.tsx`. All header controls remain visible and
reachable at 360px.

### 10. State + draft persistence — [TESTED ✓]

Selected language, per-language code, custom input, and editor
settings are plain React state (`useState`/`useCallback` in
`use-code-drafts.ts` + `SolvingWorkspace`); no new state-management
dependency. Drafts persist in localStorage scoped by auth scope +
problem slug + language — verified keys in the browser:
`bytevanta:workspace-draft:v1:guest:sum-of-two-indices:python`
(and `:cpp`, `:java`), `bytevanta:workspace-input:v1:guest:...`,
`bytevanta:editor-settings:v1`. Persistence across a full page
reload was verified: a typed comment (`# persist-me-3a`) was still
in the Python draft after reload. Auth tokens are never written to
localStorage/sessionStorage — auth still lives only in the backend's
HttpOnly cookie.

### 11. Engineering — [TESTED ✓]

- Strict TS: `npx tsc --noEmit` exit 0 (see §5).
- Split components: ten workspace components, none monolithic;
  editor config (`src/lib/workspace.ts`) separate from presentation.
- Accessibility: labels on the language select, font-size/theme
  controls, custom input textarea, and Run/Submit buttons
  (verified by the Playwright script addressing controls by role
  and accessible name, e.g. `#workspace-language`).
- Loading / failure / empty states: editor loading skeleton,
  initialisation failure state with Retry, problem loading /
  not-found / error states preserved from Stage 2.
- No change to auth behaviour or API integration; **no backend
  changes**; the 49 backend tests still pass (see §5).

**One real bug found and fixed during verification:** the editor
was initially fully controlled (`value` prop). At fast typing
(~10ms/keystroke) characters were silently dropped — if the user
typed ahead of React state, @monaco-editor/react's value-sync
effect overwrote the model with the stale prop (observed:
"# my python note" became "# my pythnnoe"). The editor is now
**uncontrolled**: the parent passes `defaultValue` and reads edits
back through `onChange`; external content changes (language switch,
reset) remount the editor via a `key` change
(`key={languageId:resetNonce}`). Fast typing at 10ms/keystroke now
preserves every character, verified in the browser (debug scripts
`debug-3i.mjs`, `debug-3j.mjs`). The mechanism is documented in a
comment in `monaco-editor-inner.tsx`.

---

## 4. Testing — commands and exact results

### Backend — 49/49, no changes

```bash
cd ~/workspace/bytevanta/backend
SECRET_KEY=test-secret-key-for-tests-only .venv/bin/python -m pytest
# 49 passed, 2 warnings in 9.25s
```

The 2 warnings are pre-existing (Starlette `BlockingPortal`
deprecation; `TestCase` collection warning). The suite ran against
the real PostgreSQL test DB via the embedded-pgserver fallback
(the system PostgreSQL install from Stage 2 did not survive the VM
replacement; the documented fallback was used, migration
`f864db2d1af2` re-applied, seed re-run: 20 problems / 10 topics /
129 test cases).

Live API checks (curl, backend on `localhost:8000`):

```bash
curl http://localhost:8000/health
# {"status":"ok","service":"bytevanta-api","version":"0.1.0","database":"ok","environment":"development"}
curl "http://localhost:8000/api/v1/problems?limit=1"   # 200, problem list serves
curl http://localhost:8000/api/v1/problems/sum-of-two-indices  # 200, detail serves
# Login (identifier + password) -> 200; GET /auth/me with the cookie -> the user.
# (An earlier curl sent `username` instead of `identifier` and got a
# 422 — that was a wrong field name in the test command, not an app bug.)
```

### Frontend — typecheck, lint, build

```bash
cd ~/workspace/bytevanta/frontend
npx tsc --noEmit   # exit 0, no errors
npm run lint       # exit 0, 0 errors, 0 warnings
npm run build      # exit 0; 8/8 routes
# Route (app): /  /_not-found  /login  /problems  /problems/[slug] (partial prerender)  /register
```

No frontend unit-test runner exists (same as Stages 1–2). No
Vitest/Jest setup was added — the headless-browser suite below is
the functional verification; a frontend unit-test setup remains
[NOT IMPLEMENTED].

### Functional verification — headless browser, 29/29 checks

Playwright (Chromium from the Playwright cache) against the live
dev servers (frontend `localhost:3000`, backend `localhost:8000`,
real PostgreSQL via pgserver). Script:
`/tmp/bytevanta-e2e/test-3a.mjs`. **29/29 checks passed.**

Checks covered: Monaco mounts; C++17 starter template loads;
problem title and difficulty badge render; Python template loads on
switch; Java template loads on switch; switching back restores the
Python draft (with a typed comment) and the C++ draft; custom input
accepts multiline text and Clear empties it; reset button enables
only after editing; reset asks for confirmation; Cancel keeps the
edited code; Confirm restores the starter template; Run and Submit
are disabled; honest execution notice shown; output panel shows the
empty state; font size 14px → 15px; theme switch to Light; expand
hides the description panel; restore brings it back; no horizontal
overflow at 1440 / 1024 / 768 / 390 / 360px (0px each); registration
works in the browser and the header shows the username; no console
errors during the session.

Console-error note: the only console errors seen in the session
were Chromium's "Failed to load resource ... 401" messages for the
auth context's `GET /api/v1/auth/me` probe while logged out — the
expected guest behaviour (401 = logged out), verified by the
message's location URL (`/api/v1/auth/me`). They are filtered in
the test with that exact correlation; a separate check asserts no
other non-2xx responses occurred. No `pageerror` (uncaught JS
exception) occurred.

Test-artifact note: Monaco renders inter-token spaces as `&nbsp;`
(U+00A0) in the DOM, so the test normalises `\u00a0` → space
before asserting on code text. The editor content itself was
always correct; only the test's string comparison needed the
normalisation (found via `debug-3h.mjs`, which showed char code
160 in the rendered line).

Registration test users (e.g. `e2e3a62561`) were created in the
local dev database during the browser checks. Harmless — the dev
DB is local and seeded data is unaffected.

### Environment re-established for verification

The VM had been replaced since Stage 2: the system PostgreSQL
install and `/tmp` were gone. Re-established exactly as documented
in Stage 2: `pgserver` (already in `backend/.venv`) with data dir
`/tmp/bytevanta-pg`, `alembic upgrade head`, `python -m app.db.seed`,
backend on port 8000, frontend `npm run dev` on port 3000. Both
servers were left running at the end of Stage 3A.

---

## 5. Brief items 12–15 — verdicts

### 12. Backend tests + live API — [TESTED ✓]

49/49 pytest, live `/health`, problem list/detail, and
login + `/me` verified by curl (see §4).

### 13. Frontend checks — [TESTED ✓]

`tsc --noEmit`, `npm run lint`, `npm run build` all exit 0 (see §4).
Frontend unit tests: [NOT IMPLEMENTED] — no test runner is
configured for the frontend, and none was added (see §4).

### 14. Functional verification — [TESTED ✓]

29/29 headless-browser checks, plus the localStorage reload check
and the fast-typing regression check (see §3 items 3, 10, 11).
Browser verification was done with headless Chromium in this VM,
not on a real user device — that is the honest scope of "browser
verification" here. No browser tool existed beyond Playwright.

### 15. Out of scope respected — [TESTED ✓]

No Judge0, no execution, no Docker execution infra, no Celery/Redis
queues, no submission models/APIs, no hidden-test execution, no
verdicts, no submission history, no leaderboards, no streaks, no
forums, no admin, no payments, no deployment changes. Stage 3B was
not started. No git commit was made.

---

## 6. Known limitations and follow-ups (not Stage 3A defects)

- **No draggable splitter / adjustable panel proportions.**
  [NOT IMPLEMENTED] — nice-to-have from the brief; expand/restore
  covers the main use case. Candidate for Stage 3B or later.
- **No frontend unit-test runner.** [NOT IMPLEMENTED] — functional
  verification is the Playwright suite in `/tmp/bytevanta-e2e/`
  (not committed; it lives outside the repo).
- **Monaco workers:** only the editor worker is loaded via a
  relative `new URL(...)`. If a future stage needs language
  workers (e.g. TypeScript language service), the worker setup
  will need revisiting.
- **Undo history resets on language switch and reset**, because the
  editor remounts (the uncontrolled-editor design, §3 item 11).
  Drafts are preserved; only the per-language undo stack is lost.
- **Stage 2 gaps carry over unchanged:** no CSRF synchroniser token,
  no email verification / forgot-password flow, no `GET /topics`
  endpoint, Docker compose still unvalidated.
- **Dev servers do not auto-start** on a machine restart; the
  re-establishment steps are in §4 and in `docs/DEVELOPMENT.md`.
