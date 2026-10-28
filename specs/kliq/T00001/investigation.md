# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00001 (kliq) |
| Investigation Type | Environment / Build |
| Severity | MEDIUM — on a fresh checkout configured from the committed `.env.example` files, web login fails for every developer; production is unaffected (its values are set at deploy), and a hand-edited `.env` works around it |
| Affected Area | auth · dev configuration (`backend/.env.example`, `backend/config/cors.php`, `webapp/.env.example`, `webapp/vite.config.ts`) · infrastructure |
| Branch Analyzed | `T00001` in `backend/` at `004ac1f` and `webapp/` at `cc743f6` (working trees even with `origin/T00001`, clean) |
| Investigation Date | 2026-10-28 |
| Investigation Run | v1 — initial (input: verify v2 Finding #6; spec v1.1, D-22) |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED

### Summary

The web dev origin moved to `http://localhost:3010` behind a Vite proxy, but the committed `backend/.env.example` still declares `SANCTUM_STATEFUL_DOMAINS=localhost:5173`. Sanctum therefore treats browser logins as stateless, and `LoginRequest` demands a `device_name` the page never sends: `422`. The fix is to align the committed env examples (and the CORS default) with spec v1.1 D-22, and to add a test that logs in from `localhost:3010` so the drift cannot return unnoticed.

---

## 2. Issue Description

- **Reported Symptom:** verify v2 Finding #6: "A fresh checkout configured from both `.env.example` files cannot log in from the web." The page shows only "Something went wrong. Please try again.".
- **Expected Behavior:** A browser login from the dev web origin takes the cookie-session path and returns `200` with a `kliq_session` cookie (spec v1.1 FR-04, FR-09, D-22, EC-21, AC-72).
- **Actual Behavior:** `422 VALIDATION_ERROR` with `errors.device_name: ["The device name field is required."]`.
- **Steps to Reproduce:**
  1. Configure `backend/.env` from `backend/.env.example` (`SANCTUM_STATEFUL_DOMAINS=localhost:5173`) and `webapp/.env` from `webapp/.env.example`.
  2. `cd webapp && npm run dev`: Vite serves `http://localhost:3010` (`strictPort`) and proxies `/api` and `/sanctum` to the API.
  3. Open `http://localhost:3010/login` and submit a valid email and password.
- **Reproduced:** YES — through the backend HTTP kernel with the committed values (`sanctum.stateful = ['localhost:5173']`, array cache and session, no database touched; verify v2 §3 Finding #6). `POST /api/v1/auth/login {email,password}` with `Origin`/`Referer` `http://localhost:3010` → `422 errors.device_name`. The same request from `http://localhost:5173` takes the stateful path (`419 CSRF_TOKEN_MISMATCH` without the XSRF header). Not reproduced in a browser: the running dev server (`node` PID 49324 on `[::1]:3010`) points at the non-disposable `kliq` database, and a login through it would write session and throttle rows there.
- **Frequency and Reach:** Always, for any developer whose `backend/.env` comes from the committed example. The author's machine works only because its uncommitted `backend/.env` lists `SANCTUM_STATEFUL_DOMAINS=localhost:3010,localhost:5173,kliq.test`.
- **First Seen:** 2026-10-26. `webapp` `7c71d1a` ("add vite proxy to herd kliq.test for same-origin cookies") and `c7198cf` ("set dev server port to 3010") moved the web origin; `backend/.env.example` has not changed since `b7fb5b1` (`git log -- .env.example` lists only that commit). Only `config/cors.php`'s default followed (`c7b47c8`).

**Error / log excerpt:**

```text
422 {"success":false,"message":"Validation failed.","error_code":"VALIDATION_ERROR","errors":{"device_name":["The device name field is required."]},"request_id":"req_01m609jdkpykdex85syv4a8xt0"}
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | `localhost:3010` is missing from the committed `SANCTUM_STATEFUL_DOMAINS`, so the browser login is not stateful and `device_name` becomes required | `backend/.env.example:43` = `localhost:5173`; Sanctum `fromFrontend()` matches the Referer/Origin against `<entry>/*` (`vendor/laravel/sanctum/src/Http/Middleware/EnsureFrontendRequestsAreStateful.php:75-91`, v4.3.3); `LoginRequest.php:34` requires `device_name` when `! $this->hasSession()`; kernel reproduction → `422 errors.device_name` from `:3010`, stateful from `:5173` | Confirmed |
| H2 | Vite's proxy (`changeOrigin: true`) rewrites `Origin`/`Referer` to the target host, so `kliq.test` would be the entry to add | `node_modules/vite/dist/node/chunks/node.js:18959` (Vite 8.3.5): `changeOrigin` sets only `outgoing.headers.host`; no other proxy code touches `origin` or `referer` (the only `headers.origin` reads, `:13598`, `:13724`, `:24588`, are Vite's own CORS and host checks) | Ruled out — the API sees `localhost:3010`, so `kliq.test` in the local `.env` is irrelevant to statefulness |
| H3 | CORS blocks the browser request | Through the proxy the page and `/api` share the origin `localhost:3010`, so the browser enforces no CORS; the response body is a validation error, so the request reached `LoginRequest` | Ruled out |
| H4 | The client bypasses the proxy and calls the API cross-site, losing the `SameSite=Lax` cookie | `webapp/app/axios/axiosInstance.ts:4-8`: `baseURL` is `''` when `MODE` is `development`, so requests stay relative and go through the proxy | Ruled out (for dev; production builds use `VITE_API_BASE_URL`, per D-22) |
| H5 | The XSRF cookie does not survive the proxy, giving `419` once the request is stateful | Not the cause of the reported `422`: with H1 the request never reaches CSRF verification. Not exercised in a browser here | Unverified — covered after the fix by AC-72 (automated) and MT-01 (manual) |
| H6 | The tests should have caught it | `backend/phpunit.xml:36-37` set the test origin to `localhost:5173`, and every login test sends `Origin: http://localhost:5173`; no test logs in from `:3010` | Confirmed (contributing: why the drift went unnoticed) |

### Root Cause

Configuration drift between the two apps. `webapp` moved its dev origin to `http://localhost:3010` behind a same-origin proxy (`webapp/vite.config.ts:20-31`), but the committed `backend/.env.example:43` still sets `SANCTUM_STATEFUL_DOMAINS=localhost:5173`, and `:6` / `:45` still name `:5173`. Sanctum's `fromFrontend()` compares the request's Referer (`localhost:3010/login/`) with `localhost:5173/*` and returns `false`. The stateful middleware (session, CSRF) is therefore skipped, `LoginRequest`'s `requiredIf(! hasSession())` makes `device_name` required, and the browser login fails with `422`.

### Evidence

- [`backend/.env.example:43`](../../../../backend/.env.example#L43) — `SANCTUM_STATEFUL_DOMAINS=localhost:5173`; `:6` `FRONTEND_URL=http://localhost:5173`; `:45` `CORS_ALLOWED_ORIGINS=http://localhost:5173` (unchanged since `b7fb5b1`)
- [`webapp/vite.config.ts:20-31`](../../../../webapp/vite.config.ts#L20) — `port: 3010`, `strictPort: true`, `/api` and `/sanctum` proxied with `changeOrigin: true` (`7c71d1a`, `c7198cf`)
- `vendor/laravel/sanctum/src/Http/Middleware/EnsureFrontendRequestsAreStateful.php:75-91` — statefulness = Referer (or Origin) matches a `SANCTUM_STATEFUL_DOMAINS` entry plus `/*`
- `node_modules/vite/dist/node/chunks/node.js:18959` — `changeOrigin` rewrites `Host` only; `Origin` and `Referer` reach the API unchanged
- [`backend/app/Http/Requests/LoginRequest.php:34`](../../../../backend/app/Http/Requests/LoginRequest.php#L34) — `Rule::requiredIf(fn () => ! $this->hasSession())` on `device_name`
- [`webapp/.env.example:1-2`](../../../../webapp/.env.example#L1) — `VITE_API_BASE_URL=` blank (the proxy target falls back to `http://localhost:8000` at `vite.config.ts:10`, wrong for Herd's `kliq.test`), and `VITE_BACKEND_URL`, which nothing reads (left behind when `79dac38` renamed the key)

### Cause Chain

Web dev server on `:3010` proxies `/api/v1/auth/login` → the API receives `Referer: http://localhost:3010/login` (Host rewritten to the target, Referer and Origin untouched) → `fromFrontend()` finds no `localhost:3010/*` entry in the committed `SANCTUM_STATEFUL_DOMAINS` → no session is started → `LoginRequest` requires `device_name` → `422 errors.device_name` → the Login page has no such input, so the user sees only the generic alert (verify v2 Finding #4)

### Confidence

High — reproduced through the HTTP kernel with the committed values, and each link traced to source (Sanctum, Vite proxy, `LoginRequest`).

### Specification Check

Code deviates from spec v1.1 §14 Config / environment and D-22 (`SANCTUM_STATEFUL_DOMAINS=localhost:3010`, `FRONTEND_URL=http://localhost:3010`, `CORS_ALLOWED_ORIGINS=http://localhost:3010`, `APP_URL=http://kliq.test`; `webapp/.env.example` `VITE_API_BASE_URL=http://kliq.test`, no other `VITE_` key) and FR-09 (CORS default `http://localhost:3010`). Fix the code; the spec already states the target values (AC-72, AC-73, EC-21).

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `backend/.env.example` | 5, 6, 43, 45 | Root cause: stale dev origin and API URL |
| `backend/config/cors.php` | 22 | Root cause, secondary: default lists `:3010` and `:5173` instead of the spec's single `http://localhost:3010` |
| `webapp/.env.example` | 1-2 | Root cause, secondary: blank proxy target; dead `VITE_BACKEND_URL` |
| `webapp/vite.config.ts` | 10, 20-31 | Trigger (correct per D-22; unchanged by the fix) |
| `webapp/app/axios/axiosInstance.ts` | 4-8 | Caller (correct per D-22; unchanged) |
| `backend/app/Http/Requests/LoginRequest.php` | 34 | Symptom surface (correct per D-12; unchanged) |
| `webapp/src/module/auth/pages/LoginPage.tsx` | 37-43 | Symptom surface: hides the field error behind a generic alert (verify v2 Finding #4) |
| `backend/phpunit.xml` | 36-37 | Coverage gap: the only tested origin is `localhost:5173` |

### Affected Data

- **Tables / models:** None
- **Already-affected records:** None
- **Read-only query to find them:**

```sql
N/A — no persisted data affected
```

### Affected Endpoints and Views

- `POST /api/v1/auth/login` (session mode) · `/login` page
- `POST /api/v1/auth/logout` and `GET /api/v1/auth/user` with the session cookie, which never exists in this state · every `AuthGuard` route
- `GET /sanctum/csrf-cookie` (responds, but the session it starts is unused by the non-stateful login)

### Dependencies

- `phpunit.xml` and every feature test keep their own `localhost:5173` test origin; changing `.env.example` and the `cors.php` default does not affect them (`phpunit.xml` overrides both keys). `CorsTest` reads config in the test environment, not the defaults.
- Developers' existing local `.env` files are not touched by the fix: they need plan §9 command 11 (merge the new values).
- Production: unaffected; its `SANCTUM_STATEFUL_DOMAINS`, `CORS_ALLOWED_ORIGINS` and `VITE_API_BASE_URL` are deployment settings (spec §14).

---

## 5. Recommended Solution

### Approach

Make the committed configuration describe the topology spec v1.1 adopted (D-22), and pin it with tests at both ends: a backend test that logs in from `localhost:3010` with the example's stateful domain, and a web test that checks the dev server block and the env example. No runtime code changes: `vite.config.ts`, `axiosInstance.ts` and `LoginRequest` already behave as specified.

### Changes

| File | Change |
| --- | --- |
| `backend/.env.example` | `APP_URL=http://kliq.test`, `FRONTEND_URL=http://localhost:3010`, `SANCTUM_STATEFUL_DOMAINS=localhost:3010`, `CORS_ALLOWED_ORIGINS=http://localhost:3010` |
| `backend/config/cors.php:22` | Default `env('CORS_ALLOWED_ORIGINS', 'http://localhost:3010')` |
| `backend/tests/Feature/Api/DevTopologyTest.php` (new) | Parse `base_path('.env.example')` and assert the four values; with `config(['sanctum.stateful' => ['localhost:3010']])`, a login from `Origin: http://localhost:3010` without `device_name` returns `200` and sets `kliq_session` (AC-72) |
| `webapp/.env.example` | The single line `VITE_API_BASE_URL=http://kliq.test` (remove `VITE_BACKEND_URL`) |
| `webapp/app/devTopology.test.ts` (new) | `vite.config.ts` for mode `development`: `server.port` `3010`, `strictPort` `true`, proxy keys `/api`, `/sanctum`; `.env.example` has a non-empty `VITE_API_BASE_URL` and no `VITE_BACKEND_URL` (AC-73) |

These are exactly plan rev 3 TASK-27 and TASK-28.

### Why This Approach

It removes the root cause (the stale example values) rather than the symptom. It needs no runtime change, because the proxy, axios switch and `device_name` rule are all as specified. It reuses the test base (`DisposableDatabaseTestCase`) and Vitest. The two new tests close the gap (H6) that let the drift through.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Add `kliq.test` (or `Sanctum::currentRequestHost()`) to the stateful domains | The API never sees `kliq.test` as the Referer/Origin (H2); `currentRequestHost()` resolves to the rewritten `Host` (`kliq.test`), which never matches the `localhost:3010` Referer |
| `changeOrigin: false` in the proxy | Herd routes by `Host`; without the rewrite the request reaches no `kliq.test` site |
| Return to web on `:5173` calling the API cross-origin | Rejected by the stakeholder (spec v1.1 D-22); with Herd's `kliq.test` the `SameSite=Lax` cookie would not flow |
| Make `device_name` optional and fall back to a session | Changes the API contract (D-12): a non-browser client without `device_name` would silently get a session instead of a `422` |

### Data Correction

Not needed. Each developer merges the new `.env.example` values into their local `.env` (plan §9 command 11).

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | Low | Only example files and a config default change; `phpunit.xml` overrides both keys, so existing tests are unaffected; the full suites run in TASK-31 |
| Data / migration | Low | No migration, no data |
| Deployment | Low | Dev-only values; production sets its own. Developers merge their local `.env` (plan §9 command 11) |
| Rollback | Low | Revert the two `.env.example` files and the `cors.php` default; delete the two new tests |

---

## 7. Fix Plan

- [x] Set `APP_URL`, `FRONTEND_URL`, `SANCTUM_STATEFUL_DOMAINS`, `CORS_ALLOWED_ORIGINS` to the v1.1 values — `backend/.env.example`
- [x] CORS default `http://localhost:3010` — `backend/config/cors.php`
- [x] Add the env-values and `:3010` stateful-login test (AC-72) — `backend/tests/Feature/Api/DevTopologyTest.php`
- [x] `VITE_API_BASE_URL=http://kliq.test`; remove `VITE_BACKEND_URL` — `webapp/.env.example`
- [x] Add the dev-server and env-example test (AC-73) — `webapp/app/devTopology.test.ts`

**Effort:** small (two config files, one default, two tests; no runtime code)

### Verification Checklist

- [x] `cd backend && php artisan test --filter "DevTopologyTest|CorsTest"` passes
- [x] `cd webapp && npm test -- app/devTopology.test.ts` passes and `npm run typecheck` exits `0`
- [x] Reproduction re-run: the kernel check with `sanctum.stateful` taken from the new `backend/.env.example` → `POST /api/v1/auth/login` from `Origin: http://localhost:3010` is stateful (`419` without the XSRF header, `200` with the CSRF cookie flow), not `422 errors.device_name`
- [ ] Regression: the whole backend suite and `npm test` pass; MT-01 walked on `http://localhost:3010` once local `.env` files are merged

---

## 8. Other Findings

- The Login page hides an unmapped field error (`device_name`) behind "Something went wrong. Please try again." — `webapp/src/module/auth/pages/LoginPage.tsx:37-43` — already tracked as verify v2 Finding #4 (same ticket); no new ticket

---

## 9. Resolution

Fixed in the working tree of branch `T00001` (uncommitted), 2026-10-28, by `/webkit-implement T00001` as plan TASK-27 (backend) and TASK-28 (web). Changes: `backend/.env.example` (`APP_URL=http://kliq.test`, `FRONTEND_URL=http://localhost:3010`, `SANCTUM_STATEFUL_DOMAINS=localhost:3010`, `CORS_ALLOWED_ORIGINS=http://localhost:3010`), `backend/config/cors.php:22` (default `http://localhost:3010`), `webapp/.env.example` (`VITE_API_BASE_URL=http://kliq.test` only); new tests `backend/tests/Feature/Api/DevTopologyTest.php` (AC-72) and `webapp/app/devTopology.test.ts` (AC-73). Verification: `php artisan test --filter "DevTopologyTest|CorsTest"` 6 passed (the stateful-login case reads `SANCTUM_STATEFUL_DOMAINS` from `.env.example` and returns `200` with `kliq_session` from `Origin: http://localhost:3010`); `npm test -- app/` 10 passed; `npm run typecheck` exit 0; whole backend suite 63 passed, `npm test` 49 passed. Open: the browser walk (MT-01) on `:3010`, which needs local `.env` files merged (plan §9 command 11).

<!-- Run history -->
