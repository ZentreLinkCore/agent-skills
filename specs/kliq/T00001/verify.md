# Webkit Verification Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00001 (kliq) |
| Branch | `T00001` in two repositories, both at `origin/T00001` plus uncommitted work (nothing from 2026-10-28 is committed yet): `backend/` (base `f2de365`, 4 commits, 99 files changed) and `webapp/` (base `5868cf5`, 16 commits, 65 files changed) |
| Specification File | [spec.md](./spec.md) — version 1.1, status Done at run start (reopened to In Progress by this run's Phase 7) |
| Verification Date | 2026-10-28 |
| Verification Run | v3.1 — fix pass 2026-10-28 by /webkit-fix: Finding #1 fixed; not re-reviewed |

**Implementation Scope**

- **Frontend:**
  - `webapp/src/module/auth/` (Login and Register pages, `AuthContext`, `useAuthApi`, `AuthGuard` / `GuestGuard` / `AdminGuard` / `LoadingScreen`, lazy route modules).
  - `webapp/src/module/home/` (`HomePage` shell, five view components in `components/`, `types.ts`, lazy route module).
  - `webapp/src/components/ui/` (`Button`, `Input` with `revealable`, `Alert`).
  - `webapp/app/axios/*`, `webapp/app/routes.tsx`, `webapp/src/types/index.ts`, `webapp/src/index.css` (token palette, light override, `.kliq-dark-scope`), `webapp/index.html`.
- **Backend:**
  - `routes/api.php`, `routes/api/auth.php` (4 routes); `AuthController`; `Register` / `Login` / `LogoutHandler`; `GetCurrentUserQuery`; `RegisterRequest`, `LoginRequest`.
  - Middleware: `AssignRequestId`, `ForgetSessionCookieForTokenLogin`, `EnsureAccountIsActive`, `EnsureUserIsAdmin`.
  - `ApiResponse`, `ApiException`; `AppServiceProvider` (limiters only); `bootstrap/app.php`.
- **Database:** `users` (`create_users_table` + `add_role_to_users_table`), Sanctum `personal_access_tokens`; `UserFactory`; `DatabaseSeeder` creates no row.
- **Other:**
  - `backend/config/{cors,sanctum,session}.php`, `backend/.env.example`, `backend/phpunit.xml`.
  - `webapp/vite.config.ts` (`:3010` + proxy), `webapp/.env.example`.
  - 68 backend tests, 75 webapp tests in 15 files.

---

## 1. Verification Summary

### Overall Status

✅ PASS (after fix pass v3.1)

### Summary

Fix pass v3.1 (2026-10-28): Finding #1 fixed by /webkit-fix and confirmed by its own scenario.

The implementation follows spec v1.1 closely. 73 of 74 AC are met, the end-to-end walk (register → login → refresh → log out, cookies, throttling, token mode, suspension, keyboard) passes 13/13 on a real stack, and no BLOCKER remains. One REQUIRED FIX is left: `webapp/index.html` still hard-codes the dark palette on `<body>`. In light mode the document body stays dark and inherited text is near-white. v2's Finding #9 fix had covered the page components and `index.css`, but not this file.

---

## 2. Specification Compliance

| Specification Area | Status | Notes |
| --- | --- | --- |
| Scope | PASS | Every Included item exists, including the v1.1 admin role, app shell and `:3010` topology. Nothing from Not Included is built: no OAuth or forgot-password UI (`grep` over `webapp/src` excluding tests finds none), no admin route, no seeded account (AC-68), and no network calls from the Home views (AC-69). |
| User Flow | PASS | Flows 1 to 5 walked on the real stack (§6: MT-01, MT-04, MT-05, MT-06), including every failure path: duplicate email, `429`, `401`, `403`, and cookie replay after logout. |
| Functional Requirements | PASS | FR-01 to FR-17 met. FR-06: 8-key payload (`CurrentUserEndpointTest`, MT-05). FR-09: `.env.example` and CORS default (`DevTopologyTest`). FR-10: `baseURL` per mode (`http.test.ts`). FR-11/12: page contents, alerts only without `fields` (page tests, MT-03). FR-13: start-up `getUser` always runs (`AuthContext.test.tsx` case 6). FR-16: role and admin middleware (`AdminAccessTest`, `UserModelTest`). FR-17: Home shell (`HomePage.test.tsx`, `views.test.tsx`). |
| Non-functional Requirements | PASS | NFR-01 to NFR-11 met. NFR-04: query counts (`LoginEndpointTest`). NFR-10: keyboard walk (MT-07). NFR-11: idle player (`HomePage.test.tsx`). `npm run lint`, `npm run typecheck` and `pint --test` all exit 0. |
| Technical Design | PASS | §8 components, classes, routes, error table (incl. `FORBIDDEN_ADMIN_ACCESS`), DB fields and migrations match. Classes added by review fixes (`ForgetSessionCookieForTokenLogin`, the five Home view components, lazy route modules) are recorded in §14 Review findings rather than in §8's tables; see Improvement #2. §8 External Services "N/A" no longer strictly holds (Improvement #1). |
| Acceptance Criteria | PASS (fixed: Finding #1) | 74/74 met after fix pass v3.1 (AC-74: the document body now follows the colour scheme). Traced by hand: AC-66 (MT-07) and AC-74 (MT-08), walked in headless Chrome (§6). |
| Edge Cases | PASS | EC-01 to EC-21 each have their handling and tests. EC-21 (dev origin not stateful) is guarded by `DevTopologyTest`, which reads the committed `.env.example`. |
| Security Requirements | PASS | Sanctum cookie and token modes, CSRF, `HttpOnly` + `SameSite=Lax` (MT-02), token expiry, limiters including non-string input (`LoginEndpointTest`, MT-04), CORS allow-list, mass assignment incl. `role` (AC-23), no credential in the repo or client (AC-68), no environment detail in the client (`grep`: none). |

---

## 3. Findings

### BLOCKER

None.

### REQUIRED FIX

#### Finding #1

- **Category:** REQUIRED FIX
- **Location:** `webapp/index.html:13`
- **Specification Reference:** §4 Not Included ("the pages follow `prefers-color-scheme`"); §10 AC-74 / §12 MT-08 ("No page keeps the other scheme"); re-opens verify v2 Finding #9 (its fix covered the page components and `index.css`, not `index.html`)
- **Problem:** `<body class="bg-[#0F1117] text-[#F9FAFB] …">` hard-codes the dark palette. Tailwind utilities outrank the `@layer base` `body` rule in `index.css`, which sets `var(--color-kliq-base)` / `var(--color-kliq-text)`. With the OS set to light, measured in headless Chrome on `/login`: `body` background `rgb(15, 17, 23)`, and the colour any element inherits `rgb(249, 250, 251)`. The pages only look right because each page root paints its own background. The dark body shows through wherever a root does not cover it (macOS overscroll, a short view), and any element without an explicit colour renders near-white text on a light surface.
- **Expected:** In light mode the body follows the light tokens, like the pages.
- **Actual:** Dark `body` and near-white inherited text in both schemes (same measurement in dark mode).
- **Required Action:** In `webapp/index.html:13`, drop `bg-[#0F1117] text-[#F9FAFB]` from `<body>` and keep `antialiased selection:bg-[#8B5CF6] selection:text-white`, so `index.css`'s token-based `body` rule applies. Add `'../../index.html'` to the "uses the theme tokens, not raw neutral hex" list in `webapp/src/test/theme.test.ts`. It fails today on `bg-[#0F1117]`.
- **Resolution:** ✅ FIXED — 2026-10-28, /webkit-fix: dropped `bg-[#0F1117] text-[#F9FAFB]` from `<body>`, so `index.css`'s token-based `body` rule applies (`webapp/index.html:13`). Test: `webapp/src/test/theme.test.ts` "leaves the document body colours to the theme tokens in index.html" (failed before, passes now). It is its own case rather than an entry in the raw-hex list, because that list also requires a `kliq-` token, which `index.html` has no reason to use. Measured in headless Chrome on `/login`: light-mode body `rgb(248, 250, 252)` with inherited text `rgb(15, 23, 42)`; dark mode unchanged.

### IMPROVEMENT

#### Improvement #1

- **Area:** Third-party request from the web client (`webapp/index.html:9-11`)
- **Current Situation:** Every page load fetches Plus Jakarta Sans and Inter from `fonts.googleapis.com` / `fonts.gstatic.com` (commit `8f4d87e`). Spec §8 External Services reads "N/A — this ticket calls no external service".
- **Suggestion:** Self-host the two fonts (bundle them with the web build), or rely on the existing system-font fallback in `--font-sans`. If the Google-hosted fonts are intended, record them in §8 External Services with the next `/webkit-specify` change.
- **Reason:** Every visitor's IP and referrer go to Google before sign-in (a privacy point in some jurisdictions), and the login page depends on a third party to render as designed.
- **Resolution:** Open

#### Improvement #2

- **Area:** Spec §8 tables vs. the review-driven structure
- **Current Situation:** `ForgetSessionCookieForTokenLogin`, the five `src/module/home/components/*View.tsx` components, `src/module/home/types.ts`, lazy route modules and `Input`'s `revealable` prop exist because of code-review v1 fixes. They are recorded in spec §14 Review findings, but not in §8's Classes and Frontend tables.
- **Suggestion:** On the next spec change, add them to §8 (a Minor edit) so the technical design lists every class and component again.
- **Reason:** Later tickets will look up the Home views and middleware in §8 first.
- **Resolution:** Open

### OUT OF SCOPE

#### Suggestion #1

- **Suggestion:** Write future commit subjects without the `T00001:` prefix.
- **Reason Not Included:** A repository rule (`.agents/rules/core/git-workflow.md` §2), not a requirement of this spec.
- **Future Consideration:** Apply to the commits of the 2026-10-28 work, which is not committed yet.

---

## 4. Security Review

| Check | Status |
| --- | --- |
| Authentication | PASS |
| Authorization | PASS |
| Input Validation | PASS |
| Data Exposure | PASS |
| API Security | PASS |

**Issues:** No security issues found.

- **Authentication:** session regenerated at login and invalidated at logout (MT-01, AC-37); tokens revoked one at a time (MT-05, AC-36).
- **Authorization:** `auth:sanctum` / `account.active` / `admin` enforced on the server (`AdminAccessTest`; MT-06 `403`).
- **Input validation:** FormRequests per §13; a non-string `email` is a throttled `422` (`LoginEndpointTest`).
- **Data exposure:** no password, credential, host or port in responses or the client (AC-21, AC-68, `grep`).
- **API security:** limiters (MT-04), CORS (AC-47, AC-48), CSRF (AC-12), mass assignment (AC-23).

---

## 5. Performance Review

| Check | Status |
| --- | --- |
| Database Queries | PASS |
| API Performance | PASS |
| Frontend Performance | PASS |
| Resource Usage | PASS |

**Issues:** No performance concerns found.

- **Database:** login is 1 SELECT + 1 UPDATE on `users`; `GetCurrentUserQuery` runs 0 queries (AC-35, AC-41).
- **Frontend:** pages are lazy-loaded (`routes.lazy.test.tsx`), the Home player is idle until play (NFR-11), and Home timers are cleared on unmount.
- **Resource usage:** token logins from a browser origin no longer re-send a session cookie (`ForgetSessionCookieForTokenLogin`, AC-32).

---

## 6. Testing Review

### Existing Tests

- **Status:** Passing.
  - `cd backend && php artisan test`: 68 passed, 440 assertions (on `kliq_test`, guarded by `DisposableDatabaseTestCase`); `./vendor/bin/pint --test` passes.
  - `cd webapp && npm test`: 15 files, 75 passed; `npm run typecheck` and `npm run lint` exit 0.
- **Implemented:** YES
- **Coverage:**
  - AC-01 to AC-73 each have an automated test.
  - The five assertions v2 found encoding deviations now assert spec v1.1: `LoginEndpointTest.php:54` (8 keys, now specified), `RegisterPage.test.tsx` case 5 (`/login` with `{registered: true}`), `GetCurrentUserQueryTest`, `HomePage.test.tsx` (badge per FR-17), and `AdminAccessTest` (no seeded account).
  - No test covers `index.html` (Finding #1).

### Manual Verification

Walked in headless Chrome (system Chrome via `playwright-core`, outside the project). The stack was a temporary backend on `php -S 127.0.0.1:8123` with `DB_DATABASE=kliq_test` and `SANCTUM_STATEFUL_DOMAINS=localhost:3011`, plus a temporary Vite dev server on `:3011` proxying to it. Before the walk, a probe registration proved the backend wrote to `kliq_test` and not to `kliq`. Both servers were stopped and `kliq_test` was emptied afterwards.

**Incident, recorded for transparency.** A first attempt used `php artisan serve`, which drops environment variables that also appear in `.env`. That attempt therefore ran against the dev database `kliq` and created one user there: `id 5`, `johnlloyd` / `user@example.com`, created 05:48:21, password `password123`. It also created up to 2 anonymous `sessions` rows and short-lived rate-limit `cache` rows. It created no tokens. The user row was left in place pending the user's decision. The corrected walk wrote nothing to `kliq` (checked).

| Scenario | Expected | Result | Status |
| --- | --- | --- | --- |
| MT-01: register → login → see user → refresh → log out → `/` again (SC-01) | `/login`; `/login` + banner; "Signed in as johnlloyd"; still signed in; `/login`; `/login` | Each step as expected on `http://localhost:3011` | PASS |
| MT-02: cookies and storage while signed in | `kliq_session` HttpOnly + Lax; `XSRF-TOKEN` readable; no token in storage | `httpOnly=true`, `sameSite=Lax`; `XSRF-TOKEN` `httpOnly=false`; local + session storage: no keys at all | PASS |
| MT-03: duplicate registration on a slow request | "This email is already registered." under Email; button disabled, "Creating account…" | Button disabled while pending (request delayed 1.2 s); field error shown; no form alert | PASS |
| MT-04: six wrong passwords in a minute | 1–5 "The provided credentials are incorrect.", 6th "Too many requests. Try again later." | Exactly that sequence | PASS |
| MT-05: native token login → user → logout → user | `200` + token, `200`, `200`, `401` | As expected; user payload has the 8 keys of AC-26 | PASS |
| MT-06: suspended account | Web login "This account is not active."; old token `403 ACCOUNT_NOT_ACTIVE` | As expected (status changed with `tinker` on `kliq_test`) | PASS |
| AC-66 / MT-07: keyboard and accessibility on `/login`, `/register` | Visual tab order; visible focus; labelled inputs; errors announced | `/login`: Email → Password → "Show password" → "Log in" → "Create an account". `/register`: Username → Email → Password → "Show password" → Confirm password → "Show password" → "Create account" → "Log in". Every stop shows a focus ring; inputs are labelled; after an empty submit every `aria-invalid` input is described by its error text. Screen-reader announcement inferred from those DOM associations, not heard | PASS (traced) |
| AC-74 / MT-08: light and dark schemes | Each page light in light mode, dark in dark mode | Pages correct in both (contrast audit: no text below 3:1 except emoji glyphs and two avatar initials that score the same in dark); the document `body` stays dark in light mode | FAIL (Finding #1) |

---

## 7. Specification Impact Decision

### NO SPEC CHANGE REQUIRED

**Reason:** Finding #1 is an implementation miss in `index.html`; the spec's §4 rule is right. The structural additions from the review fixes are already recorded in §14 Review findings by `/webkit-fix`. Adding them to §8 is optional (Improvement #2) and corrects no spec error.

---

## 8. Final Recommendation

### READY FOR MERGE

**Conditions:**

- No blockers
- No required fixes (Finding #1 fixed in fix pass v3.1)

<!-- Run history -->
- v1 — 2026-10-26 — initial full verification run; 0 BLOCKER, 0 REQUIRED FIX; applied a Case 1 edit for `users.role` — ✅ PASS (READY FOR MERGE)
- v2 — 2026-10-28 — full re-run: 1 BLOCKER, 8 REQUIRED FIX; §7 Case 2 settled by spec v1.1 — ❌ FAILED (FIX REQUIRED BEFORE MERGE)
- v2.1 — 2026-10-28 — fix pass by /webkit-fix: Findings #1–#5 and #9 fixed; #6–#8 resolved under spec v1.1 — ✅ PASS (1 AC pending manual check) (after fix pass v2.1)
- v3 — 2026-10-28 — full re-run against spec v1.1: 73/74 AC, MT-01–MT-07 walked 13/13; 1 REQUIRED FIX (`index.html` body) — ⚠ PASS WITH FIXES
