# Ticket Summary — Account registration & login (Sanctum, cookie + token) and the /api/v1 base

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00001 (kliq) |
| Feature | Account registration & login (Sanctum, cookie + token) and the /api/v1 base |
| Branch | `T00001` in `backend/` (base `f2de365`) and `webapp/` (base `5868cf5`). Summarized from the working tree: the 2026-10-28 work is not committed or merged yet, and the remote branches still end at `004ac1f` / `cc743f6` |
| Spec | spec.md v1.1 — Done |
| Plan | plan.md rev 3 — Done (31/31 tasks) |
| Summary Run | v2 — 2026-10-28 — after design review v1–v2, their fix passes, and refactor v1 |
| Sources | spec v1.1, plan rev 3, task.md, context.md v1 (+ touched-files, dependency-map), investigation v1, verify v3.1, code-review v2, design-review v2.1, refactor v1 |

---

## 1. Feature Purpose

Kliq's first slice adds:

- four versioned endpoints, `POST /api/v1/auth/{register,login,logout}` and `GET /api/v1/auth/user`, on Laravel Sanctum;
- the response and error envelope, error codes, request IDs, rate limits and CORS/Sanctum setup that every later ticket inherits;
- a `users` table with a `user` / `admin` role;
- a React web client with Register, Login and a signed-in Home app shell.

Web clients get a cookie session. Native clients send `device_name` and get a bearer token from the same login endpoint. (spec §1–§2, D-01)

## 2. Status

- Context: v1 written before the spec (context.md)
- Specify: spec v1.1 (Major, 2026-10-28) Done; plan rev 3 Done, 31/31 tasks (spec.md, plan.md)
- Implement: TASK-01–TASK-23 on 2026-10-26, TASK-24–TASK-30 on 2026-10-28; TASK-31 ticked by `/webkit-fix`. task.md §1 still shows "30/31", a stale view; plan.md wins with 31/31 (plan.md, task.md)
- Investigate: dev-config login failure, ✅ ROOT CAUSE CONFIRMED, fixed (investigation.md §1, §9)
- Verify: v3.1 ✅ PASS (after fix pass v3.1), 74/74 AC; MT-01–MT-08 walked in headless Chrome on a disposable stack (verify.md)
- Code review: v2 APPROVED, no findings; all seven v1 fixes re-confirmed (code-review.md)
- Design review: v1 found 6 HIGH + 1 MEDIUM (Home-shell contrast, collapse below `md`), all fixed in v1.1; v2 (after the refactor) found 1 HIGH + 1 MEDIUM; #8 fixed in v2.1 → APPROVED WITH COMMENTS (after fix pass v2.1), MEDIUM #9 open, optional (design-review.md)
- Refactor: v1 applied design-review v1 Ideas #1 (`light-dark()` tokens), #3 (accent text tokens), #4 (`motion-safe:`) → ⚠ PRESERVED WITH UNVERIFIED AREAS: computed styles identical in Chrome, but the browser floor rises and Firefox / Safari were not run (refactor.md §1, §5)
- **Done.** Waits only on: committing and merging the uncommitted work, and plan §9 user commands 11 and 12 (task.md §4). The browser-floor question (§6) is a spec decision, not a blocker

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `backend/routes/api.php`, `routes/api/auth.php` | A | API | `/api/v1` group, four auth routes (FR-01, TASK-10–13) | planned + changed |
| `backend/bootstrap/app.php` | A | backend | `statefulApi()`, `account.active` and `admin` aliases, `AssignRequestId` + `ForgetSessionCookieForTokenLogin` prepends, one exception renderer (FR-02, D-03) | planned + changed |
| `backend/app/Http/Controllers/Auth/AuthController.php` | A | backend | thin controller; sets the token-mode flag (FR-03–06; code-review v1 #2) | planned + changed |
| `backend/app/Handlers/{Handler,Auth/RegisterHandler,Auth/LoginHandler,Auth/LogoutHandler}.php` | A | backend | register in a transaction with the 409 race, login with dummy hash and status check, logout per mode (FR-03–05) | planned + changed |
| `backend/app/Queries/{Query,Auth/GetCurrentUserQuery}.php` | A | backend | 8-key user payload, 0 queries (FR-06, D-19) | planned + changed |
| `backend/app/Http/Requests/{RegisterRequest,LoginRequest}.php` | A | backend | normalize and validate; `device_name` required without a session (§13, D-12) | planned + changed |
| `backend/app/Http/Responses/ApiResponse.php`, `app/Exceptions/ApiException.php` | A | backend | the envelope and error table (FR-02) | planned + changed |
| `backend/app/Http/Middleware/{AssignRequestId,EnsureAccountIsActive}.php` | A | backend | request ID (D-15); `account.active` (FR-07) | planned + changed |
| `backend/app/Http/Middleware/EnsureUserIsAdmin.php` | A | backend | `admin` middleware (FR-16; added during implementation, specified in v1.1) | changed, not planned |
| `backend/app/Http/Middleware/ForgetSessionCookieForTokenLogin.php` | A | backend | no session cookie on a browser token login (AC-32; code-review v1 #2) | changed, not planned |
| `backend/app/Models/User.php`, `database/factories/UserFactory.php`, `database/seeders/DatabaseSeeder.php` | M | backend / DB | statuses, roles, `role` not fillable; seeder creates no row (FR-14, FR-16, D-21) | planned + changed |
| `backend/app/Providers/AppServiceProvider.php` | M | backend | `auth-login` / `auth-register` limiters, defensive `email` read; no Gate (FR-08, D-20; code-review v1 #1) | planned + changed |
| `backend/database/migrations/0001_01_01_000000_create_users_table.php` | A | DB | `users` columns and indexes (§8 Database) | planned + changed |
| `backend/database/migrations/2026_10_26_100000_add_role_to_users_table.php` | A | DB | `users.role` (spec §8 Migrations; missing from plan §3) | changed, not planned |
| `backend/database/migrations/2026_10_26_050927_create_personal_access_tokens_table.php` | A | DB | Sanctum tokens, generated by `install:api` (plan §9 command 3) | changed, not planned |
| `backend/config/{cors,sanctum}.php`, `.env.example`, `phpunit.xml` | A | config | CORS default `:3010`, 43,200-minute tokens, dev keys, `kliq_test` (FR-09, D-22) | planned + changed |
| `backend/tests/**` (20 test files) | A | tests | 68 tests: envelope, CORS, routes, schema, endpoints, limiters, admin, seeder, dev topology (plan §3; plus `LoginHandlerTest`, `TokenLoginCookieMiddlewareTest` from code-review v1 #2) | planned + changed (2 not planned) |
| `backend/` framework scaffold (`artisan`, `bootstrap/providers.php`, `composer.json`, `package.json`, `config/{app,auth,cache,database,filesystems,logging,mail,queue,services,session}.php`, cache/jobs migrations, `resources/*`, `routes/{console,web}.php`, `tests/TestCase.php`, `ExampleTest`s, `vite.config.js`, `README.md`) | A / M | scaffold | generated by `laravel new` (plan §9 command 2) | changed, not planned |
| `webapp/app/axios/{http,axiosInstance,axiosInterceptors,axiosApiErrors}.ts` | A | frontend | `http` wrapper, `ApiError`, `auth:unauthorized`; `baseURL` `''` in dev (FR-10, D-22) | planned + changed |
| `webapp/app/routes.tsx`, `src/module/*/route/*.routes.tsx` | A | frontend | route table; lazy pages in `Suspense` (FR-13; code-review v1 #3) | planned + changed |
| `webapp/src/module/auth/api/auth.api.ts`, `context/AuthContext.tsx` | A | frontend | `useAuthApi`; auth state, `getUser` on every mount, `register` only registers (FR-13; verify v2 #2, #3) | planned + changed |
| `webapp/src/module/auth/guards/{AuthGuard,GuestGuard,LoadingScreen}.tsx` | A | frontend | redirects by status (FR-13) | planned + changed |
| `webapp/src/module/auth/guards/AdminGuard.tsx`, `guards/index.ts` | A | frontend | role redirect, unused by any route (FR-16) | changed, not planned |
| `webapp/src/module/auth/pages/{LoginPage,RegisterPage}.tsx` | A | frontend | forms, field errors, banner; no OAuth or forgot-password stubs (FR-11, FR-12; verify v2 #1, #4, #5) | planned + changed |
| `webapp/src/module/home/pages/HomePage.tsx` | A | frontend | app shell: nav, profile, Log out, admin dialog, shared chat / player state (FR-17, D-23) | planned + changed |
| `webapp/src/module/home/components/*View.tsx` (5), `home/types.ts` | A | frontend | Home, Explore, Messages, Parties and Settings views split out (code-review v1 #3); AA shades, token utilities, `motion-safe:` (design-review v1 #2–#5, #7, v2 #8; refactor v1) | changed, not planned |
| `webapp/src/module/home/components/ProfileFooter.tsx` | A | frontend | profile and Log out, rendered in the sidebar and `md:hidden` in `<main>` (design-review v1 #6) | changed, not planned |
| `webapp/src/components/ui/{Button,Input,Alert,index}.ts(x)` | A | frontend | design-system subset; `Input` `revealable` toggle; `Button` scale behind `motion-safe:` (FR-15; code-review v1 #4; refactor v1) | planned + changed |
| `webapp/src/types/index.ts`, `src/App.tsx` | A / M | frontend | shared types incl. `role` / `is_admin`; app root (FR-10, FR-13) | planned + changed |
| `webapp/src/index.css`, `webapp/index.html` | M / A | frontend | one `light-dark()` declaration per token, `color-scheme` on `:root` / `.kliq-dark-scope`, accent text tokens, AA muted shade; body follows the scheme (§4; verify v2 #9, v3 #1; code-review v1 #7; design-review v1 #1; refactor v1) | planned + changed (`index.html` not planned) |
| `webapp/vite.config.ts`, `vitest.config.ts`, `.env.example`, `package.json`, `tsconfig.app.json`, `tsconfig.node.json` | A | config | `:3010` + proxy, Vitest, `VITE_API_BASE_URL` (D-22, TASK-02, TASK-03) | planned + changed |
| `webapp/**/*.test.ts(x)` (16 files) | A | tests | 92 tests incl. `routes.lazy`, `views`, `theme`, `devTopology`, `designFit` (plan §3; 4 added by fixes and the refactor) | planned + changed (4 not planned) |
| `webapp/` scaffold (`eslint.config.js`, `tsconfig.json`, `src/main.tsx`, `src/App.css`, `src/assets/*`, `README.md`) | A / M | scaffold | generated by `npm create vite` (plan §9 command 6) | changed, not planned |

Totals: 140 files excluding vendor, lock files and `storage/` / `public/` placeholders. 85 planned + changed, 55 changed but not planned, 0 planned but not changed (plan §3 ∪ working-tree diff; +2 since summary v1: `ProfileFooter.tsx`, `designFit.test.ts`).

## 4. Architecture Decisions

- Hybrid auth on one login endpoint: web cookie session, native `device_name` token, both `auth:sanctum` (spec §15 D-01, confirmed 2026-10-26)
- SRS envelope `success` / `message` / `data` / `error_code` / `errors` / `request_id`, rendered centrally with no controller `try/catch`, a deliberate departure from `backend.md` §2 (D-02, D-03)
- `users`: `last_login_at`, five lower-case statuses as `varchar` + constants, `bigint` id, soft deletes, plain email, lower-cased and trimmed identifiers (D-04–D-08)
- Sessions on the `database` driver; login limiter keyed by email + IP with a per-IP cap; `account.active` on every protected route, logout exempt (D-09–D-11)
- Duplicates are `422`, the unique-index race is `409`; logout is `200` with `data: null`, and the client always clears its state; `request_id` is `req_` + lower-case ULID (D-13–D-15)
- Web layout `app/` + `src/module/<domain>/`; flat FormRequests; PHPUnit on PostgreSQL `*_test`, Vitest for the web (D-16–D-18)
- v1.1: clients read `role` and `is_admin`; the `admin` middleware is the only enforcement point (`FORBIDDEN_ADMIN_ACCESS`, no Gate); `role` is not mass-assignable and nothing is seeded (D-19–D-21)
- v1.1: dev topology is Vite `:3010` proxying to Herd `kliq.test`, so dev requests are same-origin; Home is an app-shell preview on mock data (D-22, D-23)
- verify v1 recorded a stakeholder's admin request as a Case 1 correction; verify v2 reclassified it as Case 2, and spec v1.1 made it a Major change (verify v2 §7, spec §16)
- Review-time structure: token-login cookie handling in its own middleware; lazy pages and five Home view components; `Input` `revealable`; neutral colours via `--color-kliq-*` tokens with `.kliq-dark-scope` for dark art panels (code-review v1 #2–#4, #7; verify v2 #9)
- Theme mechanism: each neutral token is one `light-dark(<light>, <dark>)` pair resolved by `color-scheme`; `.kliq-dark-scope` is only `color-scheme: dark`; violet text uses `--color-kliq-accent-text` / `--color-kliq-accent-on-tint` (refactor v1 §3; design-review v1 Ideas #1, #3)
- Decorative motion (pulse, ping, bounce, floating reactions, hover / press scale) runs only without `prefers-reduced-motion`; `animate-spin` stays (refactor v1 §3; design-review v1 Idea #4)

## 5. Important Constraints

- No account or credential is seeded, committed or rendered by the web client (spec §14 Review findings, verify v2 #1)
- Registration never logs in; the web client goes to `/login` with `{registered: true}` (verify v2 #2, A-10)
- The auth provider starts `loading` and calls `getUser` on every mount; no auth state in browser storage (verify v2 #3, NFR-03)
- A `422` with `fields` shows field errors only; the form Alert is for errors without fields (verify v2 #4)
- No OAuth or forgot-password UI until their tickets (verify v2 #5, spec §4)
- The committed `.env.example` files must keep `localhost:3010` stateful, or web login fails with `422 device_name`; `DevTopologyTest` guards this (verify v2 #6, investigation root cause, EC-21)
- Pages and `<body>` follow `prefers-color-scheme` through the tokens; no raw neutral hex in pages; dark art panels use `.kliq-dark-scope` (verify v2 #9, v3 #1, code-review v1 #7; `theme.test.ts`)
- Home-shell text meets WCAG AA in both schemes: 600-shade CTA gradients, accent text tokens, emerald / rose / amber 800 on `/20` tints, 700-shade avatar fills, light muted `#475569`; no raw `[#8B5CF6]` / `[#3B82F6]` (design-review v1 #1–#5, #7, v2 #8; `designFit.test.ts`)
- Below `md` the channel sidebar collapses and the profile footer (Log out) renders in `<main>`; below `xl` the details sidebar collapses (design-review v1 #6)
- Motion classes in the shell and `Button` stay behind `motion-safe:` (refactor v1; `designFit.test.ts`)
- Rate-limiter keys read request input defensively; malformed input is a throttled `422`, never a `500` (code-review v1 #1)
- Authorization is server-side (`auth:sanctum`, `account.active`, `admin`); `AdminGuard` and the Admin badge are display only (spec §13)
- Never call `Hash::make` on `users.password`: the `hashed` cast already hashes it (spec §14 pitfalls)
- An admin route lists `['auth:sanctum', 'account.active', 'admin']`; a new domain adds `routes/api/<domain>.php` inside the `v1` group (spec §14 Later tickets)
- Do not change: `.agents/workspace/guides/kliq/**`, kit files, `graphify-out/` (it indexes another product), other tickets, profiles (T00002), forgot/reset/verification routes, `mobapp/` (spec §14, touched-files Do NOT touch)

## 6. Open Items

- No required finding is open (verify v3.1 ✅ PASS, code-review v2 APPROVED, design-review v2.1 APPROVED WITH COMMENTS, task.md §3 all ticked).
- **Spec clarification:** which browsers are supported. `light-dark()` needs Chrome 123+, Safari 17.5+ or Firefox 120+. Tailwind v4 runs from Chrome 111 / Safari 16.4, and the build keeps `light-dark()` in custom properties, so in Chrome 111–122 and Safari / iOS 16.4–17.4 every token is invalid. The decision goes through `/webkit-specify`: keep that floor, add a dark-only fallback, or revert the refactor's Moves A–B (design-review v2 INFO; refactor v1 §5 Behavior change 2)
- Not checked in Firefox or Safari: browser-drawn parts now follow dark mode via `color-scheme` (refactor v1 §5 Unverified areas)
- Owner decisions on design-system drift: move `--color-kliq-violet` / `--color-brand` / base to the brand palette (`#7C3AED`, `#080A12`) or update the brand document; reword `ui-design.md` §1 to accept scheme-aware tokens and the `motion-safe:` micro-transition (design-review v2 Drift)
- Commit and merge the uncommitted 2026-10-28 work in `backend/` (22 changes) and `webapp/` (23 changes); then re-run this summary to confirm the file list against the merged branch (git status, task.md §4)
- User commands: plan §9 #11 (merge the v1.1 `.env` values) and #12 (retire the published `softdev` / `admin123` account wherever `db:seed` ran) (task.md §4)
- MT-07's screen-reader part was inferred from DOM label and description links, not heard (verify v3 §6)

**Optional, not scheduled:** verify v3: 2 IMPROVEMENT, 1 OUT OF SCOPE (commit-subject prefix); code-review v2: none; design-review v2: MEDIUM #9 (`py-0.2` generates no CSS on 6 chips → `py-0.5`).

## 7. Future Improvements

- Rail → drawer shell below `md`; status "on-tint" text tokens (amber / emerald / rose); a dark-only `@supports` fallback for browsers without `light-dark()` (design-review v2 Ideas #1–#3)
- Self-host or drop the Google-hosted fonts, or record them under spec §8 External Services (verify v3 Improvement #1)
- List the review-added classes and components in spec §8 (verify v3 Improvement #2)
- Forgot / reset / change password (spec §4 → roadmap row 06); email verification and `pending_verification` (row 07)
- Profiles and avatar, inserted inside `RegisterHandler`'s transaction (spec §4, §14 → T00002)
- Active-session / device list and log-out-everywhere (row 08); token pruning and Redis (rows 40, 41)
- Role assignment, admin endpoints and dashboard, permissions and policies (rows 05, 19, 38)
- Real data in the Home views: messaging and channels, realtime (T00004), settings and theme toggle (row 26), with their keyboard pass (spec §4)
- Mobile and desktop clients on the token mode (rows 46, 62); refresh tokens, 2FA, OAuth, CAPTCHA; welcome email, login audit (rows 39, 42); `last_seen_at` presence (row 09) (spec §4)

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.1 | Done | Exact API contracts, error table, the 74 acceptance criteria, EC-01–EC-21, D-01–D-23 |
| [plan.md](./plan.md) | rev 3 | Done | Per-task files and Done-when, the Acceptance Walk, plan §9 user commands |
| [task.md](./task.md) | — | Done | Activity log of every skill run, what the ticket waits on |
| [context.md](./context.md), [touched-files.md](./touched-files.md), [dependency-map.md](./dependency-map.md) | v1 | — | SRS references and the Do NOT touch list |
| [investigation.md](./investigation.md) | v1 | ✅ ROOT CAUSE CONFIRMED, fixed | Why the dev-config login failed; the proxy / stateful-domain mechanism |
| [verify.md](./verify.md) | v3.1 | ✅ PASS (after fix pass v3.1) | AC-by-AC evidence, the MT-01–MT-08 walk, the dev-database incident record |
| [code-review.md](./code-review.md) | v2 | APPROVED | Re-check of each review fix, INFO notes (Home view state now resets on tab switch) |
| [design-review.md](./design-review.md) | v2.1 | APPROVED WITH COMMENTS (after fix pass v2.1) | Measured contrast ratios, the open MEDIUM #9, design-system drift, enhancement ideas with sketches |
| [refactor.md](./refactor.md) | v1 | ⚠ PRESERVED WITH UNVERIFIED AREAS | Computed-style snapshot evidence, the known browser-floor change, what was deliberately not done |

<!-- Run history -->
- v1 — 2026-10-28 — initial: 138 files (85 planned + changed, 53 not planned), 23 decisions, 3 open items (0 required)
