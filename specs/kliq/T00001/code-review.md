# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00001 (kliq) |
| Branch | `T00001` in `backend/` (base `f2de365`, 99 files changed) and `webapp/` (base `5868cf5`, 65 files changed); committed work plus all uncommitted 2026-10-28 changes (`/webkit-implement`, two `/webkit-fix` passes) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-10-28 |
| Review Run | v2 — full re-review after fix pass v1.1. Every `✅ FIXED` line was re-checked against the code and its tests. The code those fixes introduced was reviewed in depth: limiter, `ForgetSessionCookieForTokenLogin`, `AuthController::login`, lazy routes, the five Home view components, `Input` `revealable`, Home timers, `index.css`, and the new tests. The rest of the high-risk set reviewed in v1 was re-read at its changed lines. |

---

## Summary

### Overall Code Quality

APPROVED

### Summary

All seven v1 findings hold up under re-review. Each fix is in place, its regression test exercises the reported failure, and the full suites pass (backend 68/68 with Pint clean; webapp 75/75 with typecheck and lint clean). No new CRITICAL, HIGH, MEDIUM or LOW issue was found in the code the fixes introduced. The one open item on the branch is spec-level and tracked by `/webkit-verify` (verify v3 Finding #1, `index.html` body colours).

---

## Changed Areas

- **Frontend:**
  - Auth pages now load lazily through `React.lazy` + `Suspense` (`LoadingScreen` fallback).
  - `HomePage` keeps the shell, the shared chat / player / reaction state and the timers. The five views are separate components in `src/module/home/components/`, with shared types in `src/module/home/types.ts`.
  - `Input` has a `revealable` password toggle, replacing three page-level copies.
  - `index.css` declares the dark palette once (`--kliq-dark-*`), read by `@theme` and `.kliq-dark-scope`.
- **Backend:**
  - The `auth-login` limiter reads `email` defensively.
  - Token-login cookie handling moved to `ForgetSessionCookieForTokenLogin`, prepended to the `api` group. The flag is set by `AuthController::login` on the original request.
  - `AssignRequestId` only assigns the request ID; `LoginHandler` no longer touches HTTP state.
- **Database:** `add_role_to_users_table` formatted by Pint; `->after()` dropped. No schema change.
- **Other:**
  - New tests: `LoginHandlerTest`, `TokenLoginCookieMiddlewareTest`, limiter and array-email cases, `routes.lazy.test.tsx`, `views.test.tsx`, the theme single-source check, and the Home timer-cleanup case.
  - Two page tests now find the submit button by name.

---

## Findings

### CRITICAL

None.

### HIGH

None.

### MEDIUM

None.

### LOW

None.

### INFO

- **Observation:** Re-check of v1's `✅ FIXED` lines, all confirmed in the current code:
  - **#1:** `AppServiceProvider.php:27-28` uses an `is_string` guard; an array `email` gives five `422`s, then `429`.
  - **#2:** `ForgetSessionCookieForTokenLogin` is prepended at `bootstrap/app.php:22-25`; `AssignRequestId` is 24 lines and sets only the header; AC-32 still passes.
  - **#3:** route modules use `lazy()`; `routes.lazy.test.tsx` proves no page module loads with the route table.
  - **#4:** `Input.tsx` renders a `<button type="button" aria-pressed>`; no `role="presentation"` toggle is left in the auth pages.
  - **#5:** `HomePage.tsx:20, 82-83` clear pending timers on unmount.
  - **#6:** `pint --test` passes for the whole backend.
  - **#7:** each dark hex appears once outside the light block.
- **Observation:** A side effect of the #3 split, not a defect. Explore's filter and search, and the Parties `viewMode` (`ExploreView.tsx:9-10`, `PartiesView.tsx:25`), now reset when the user leaves the view and comes back; before the split they lived in `HomePage` and persisted across tabs. No requirement asks for persistence in these mock views (FR-17). If it is wanted, lift those three states back into `HomePage` and pass them down as props, like the chat state.
- **Observation:** `pendingTimersRef` (`HomePage.tsx:20`) keeps every timer id until unmount, including ids that already fired: a few bytes per reaction, cleared on unmount. Negligible.
- **Observation:** `AuthController::login` sets the token-mode flag through `request()` rather than `$request`, because a FormRequest holds a copy of the attributes. The inline comment explains why, and the AC-32 endpoint test guards it.
- **Observation:** Tracked elsewhere, not re-listed here:
  - `webapp/index.html:13` hard-codes the dark palette on `<body>` (verify v3 Finding #1, REQUIRED FIX).
  - Google Fonts are loaded from `index.html:9-11` (verify v3 Improvement #1).
- **Observation:** Not reviewed in depth: framework generator output with no ticket logic, unchanged since v1. Backend: `config/{app,auth,cache,database,filesystems,logging,mail,queue,services}.php`, `resources/*`, `routes/console.php`, `routes/web.php`, `artisan`, `vite.config.js`, `tests/*/ExampleTest.php`. Webapp: `eslint.config.js`, `tsconfig*.json`, `src/main.tsx`, `src/App.css`, `src/assets/*`.

---

## Positive Feedback

- Every fix in v1.1 ships with a regression test that reproduces the reported failure. That includes the `ErrorException` from the limiter, the attribute bag being copied into a FormRequest (caught by AC-32 during the fix), and the exact timer id cleared on unmount, so the fixes are pinned rather than described.
- `ForgetSessionCookieForTokenLogin` gives AC-32 one named home. It documents why it must sit outside the stateful middleware, and both `LoginHandler` and `AssignRequestId` are back to a single job.
- The Home split keeps the JSX of each view as it was and moves only view-local state. `views.test.tsx` renders each view on its own, so later tickets can replace one file without touching the others.
- `Input`'s `revealable` turns three inaccessible copies into one real button with `aria-label` and `aria-pressed`. The keyboard walk in verify v3 (MT-07) confirms the tab order includes it.
- `theme.test.ts` reads sources from disk after finding that Vitest serves CSS as an empty module, so the raw-hex and single-source checks cannot pass vacuously.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings. Merge after verify v3 Finding #1 is fixed (`/webkit-fix T00001 --verify`); the ticket's spec conformance is graded there.

<!-- Run history -->
- v1 — 2026-10-28 — initial: 1 HIGH, 3 MEDIUM, 3 LOW — CHANGES REQUIRED
- v1.1 — 2026-10-28 — fix pass by /webkit-fix: Findings #1–#7 fixed — APPROVED (after fix pass v1.1)
