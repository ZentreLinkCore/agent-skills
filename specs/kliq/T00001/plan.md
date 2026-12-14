# Implementation Plan — Account registration & login (Sanctum, cookie + token) and the /api/v1 base

## Metadata

| Field | Value |
| --- | --- |
| Project Name | kliq |
| Ticket Number | T00001 |
| Feature Name | Account registration & login (Sanctum, cookie + token) and the /api/v1 base |
| Specification | `.agents/specs/kliq/T00001/spec.md` |
| Based on Spec Version | 1.1 |
| Plan Revision | 3 |
| Created Date | 2026-10-26 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | kliq — resolved from the named ticket folder `.agents/specs/kliq/T00001/`; `project-gate.md` has no `kliq` row, so the (React) rule set applies as the nearest model (spec A-02). No Kliq code exists: `ls -d backend webapp` (2026-10-26) → `No such file or directory` for both |
| Backend | Laravel 11 or newer skeleton in `backend/` (spec A-04), Sanctum from `php artisan install:api`; `app/Queries/Auth/`, `app/Handlers/Auth/`, `app/Http/Controllers/Auth/`, FormRequests flat in `app/Http/Requests/`; `routes/api.php` orchestrator plus `routes/api/auth.php`; `bootstrap/app.php` holds routing, middleware and exception rendering |
| Frontend | React 19 + `react-router-dom` 7 + Tailwind CSS 4 + TypeScript (strict) on Vite, in `webapp/`; layout `app/` and `src/module/<domain>/`; `.ts` and `.tsx` only; `@` alias points at `webapp/` |
| HTTP client | `@/app/axios/http` — already unwrapped (resolves to `response.data`); never add a second `.data` |
| State | React Context + hooks; this feature's state is `webapp/src/module/auth/context/AuthContext.tsx` |
| Database conventions | Real foreign keys (`foreignId()->constrained()`), `<parent>_id` columns, `softDeletes()` (`database.md` §3 (React)); this ticket has no foreign key |
| Design system | `webapp/src/components/ui/` (new barrel: `Button`, `Input`, `Alert`); tokens in `webapp/src/index.css` |
| Reference implementation | None in this repo. The nearest model is the kit text: `backend.md` §1–§2, §4 and `frontend-react.md` §2–§3 |
| Checks | Backend: `php -l <file>` on each PHP file written, and `./vendor/bin/pint --test` when `backend/vendor/bin/pint` exists. Frontend: `cd webapp && npm run typecheck && npm run lint`. Build: `node .agents/scripts/check-changed.mjs` does not apply to `webapp/` (it hardcodes `resources/` and needs a git repository and a root `vite.config`); `npm run build` runs only in TASK-02 and TASK-23, because `vite.config.ts` and `package.json` change there (`testing.md`: config changes reach the whole bundle) |
| Tests | Backend: `cd backend && php artisan test --filter <Name>`; feature tests extend `Tests\Feature\DisposableDatabaseTestCase` (PostgreSQL `kliq_test`, `RefreshDatabase`; skips unless the database name ends `_test`); with no `kliq_test` and Docker available, start a throwaway `postgres` container, create `kliq_test`, pass `DB_*` through the process environment, then remove it; with neither, report `written, not run — <reason>` and the command. Frontend: `cd webapp && npm test -- <path>` (Vitest, set up in TASK-03) |

**Prerequisites:** §9 commands 1–4 and 6 (git, the two scaffolds, the databases) have run before TASK-01; command 5 runs before TASK-07. If `backend/` or `webapp/` is missing when `/webkit-implement` starts, stop and list the missing command.

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Laravel API app `backend/` | `ls -d backend webapp`; `grep -c -i kliq graphify-out/graph.json` → `0`; `context.md v1 — find … -iname '*kliq*' finds only .agents/workspace/guides/kliq and .agents/specs/kliq` | NONE | CREATE (by §9 command 2) — nothing exists to extend |
| Sanctum (`config/sanctum.php`, tokens migration) | `backend/composer.json` (absent); `context.md v1 — touched-files §2` | NONE | CREATE (by §9 command 3, `install:api`) |
| `users` migration | After §9 command 2: `backend/database/migrations/0001_01_01_000000_create_users_table.php` (Laravel 11+ name; verify before editing, and if it differs, edit the migration that creates `users`) | Scaffold file | EXTEND — a second `create_users_table` would duplicate the scaffold's `users` table |
| `User` model, `UserFactory`, `DatabaseSeeder` | `backend/app/Models/User.php`, `backend/database/factories/UserFactory.php`, `backend/database/seeders/DatabaseSeeder.php` after §9 command 2 | Scaffold files | EXTEND — they already model `users`; only the columns change |
| `EnsureUserIsAdmin`, `admin` alias (v1.1) | Read 2026-10-28: `backend/app/Http/Middleware/EnsureUserIsAdmin.php:12-20`, `backend/bootstrap/app.php:24-27`; `php artisan route:list --path=api` (no route uses it) | Exists (commit `004ac1f`) | REUSE — matches FR-16 as written; no change |
| `AdminGuard`, `LoadingScreen` (v1.1) | `ls webapp/src/module/auth/guards/` and read `AdminGuard.tsx:6-23` (2026-10-28) | Exist (commit `3029c86`) | REUSE — matches FR-16; only its test is completed |
| Dev server and axios `baseURL` switch (v1.1) | Read 2026-10-28: `webapp/vite.config.ts:20-31`, `webapp/app/axios/axiosInstance.ts:4-8` | Exist | REUSE — match D-22; only the `.env.example` files and the CORS default change |
| Home app shell (v1.1) | Read 2026-10-28: `webapp/src/module/home/pages/HomePage.tsx` (1,949 lines; `isPlaying` at :35, admin dialog at :1867-1949) | Exists | EXTEND — two edits for FR-17 (idle player, dialog text); the theme pass is verify v2 Finding #9 |
| `ApiResponse`, `ApiException`, `AssignRequestId`, `EnsureAccountIsActive` | `backend/app/` (absent); generic names `Response`, `Envelope`, `Middleware` in `context.md v1 — touched-files §2: same search → no match` | NONE | CREATE — no envelope, exception or middleware of this kind exists |
| `Handler`, `Query` base classes; `RegisterHandler`, `LoginHandler`, `LogoutHandler`, `GetCurrentUserQuery`, `AuthController`, `RegisterRequest`, `LoginRequest` | `backend/app/Handlers`, `backend/app/Queries`, `backend/app/Http` (absent); `context.md v1 — touched-files §2` | NONE | CREATE — `backend.md` §1 requires the base classes; none exist in Kliq |
| `routes/api.php`, `bootstrap/app.php`, `AppServiceProvider`, `config/cors.php`, `config/sanctum.php`, `.env.example`, `phpunit.xml` | Scaffold files after §9 commands 2–4 | Scaffold files | EXTEND — one orchestrator, one bootstrap file, one provider; `routes/api.php` is replaced to remove the sample route |
| `routes/api/auth.php` | `backend/routes/api/` (absent) | NONE | CREATE — domain route file per `backend.md` §4 |
| `Tests\Feature\DisposableDatabaseTestCase` | `backend/tests/` (absent). SubHRMS's class of the same name belongs to another product | NONE | CREATE — `testing.md` requires a disposable-database base class per project |
| Web HTTP client, shared types | `webapp/` (absent); `context.md v1 — touched-files §2: find … -iname '*kliq*' → no webapp` | NONE | CREATE — `frontend-react.md` §3 describes the shape; nothing to reuse |
| `Button`, `Input`, `Alert` (design system) | `webapp/src/components/ui/` and generic names `Button`, `TextField`, `Banner` (absent) | NONE | CREATE — Kliq has no design system yet; a three-component subset |
| Auth module (`api`, `context`, `guards`, `pages`, `route`) and `home` module | `webapp/src/module/` (absent) | NONE | CREATE — first feature module |
| `webapp/package.json`, `vite.config.ts`, `tsconfig.app.json`, `tsconfig.node.json`, `src/index.css`, `src/App.tsx` | Scaffold files after §9 command 6 | Scaffold files | EXTEND — alias, tokens, scripts and the app root |
| Web test runner | `webapp/package.json` `scripts.test` and `devDependencies` after §9 command 6 | NONE | CREATE — `testing.md` "Setting up a missing frontend runner" (React + Vite row) |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `backend/phpunit.xml` | Modify | TASK-01 | NFR-08 |
| 2 | `backend/tests/Feature/DisposableDatabaseTestCase.php` | Create | TASK-01 | NFR-08 |
| 3 | `webapp/package.json` | Modify | TASK-02, TASK-03 | NFR-07, NFR-08 |
| 4 | `webapp/vite.config.ts` | Modify | TASK-02 | FR-10 |
| 5 | `webapp/tsconfig.app.json` | Modify | TASK-02 | NFR-07 |
| 6 | `webapp/src/index.css` | Modify | TASK-02 | FR-15 |
| 7 | `webapp/.env.example` | Create | TASK-02 | FR-10 |
| 8 | `webapp/vitest.config.ts` | Create | TASK-03 | NFR-08 |
| 9 | `webapp/tsconfig.node.json` | Modify | TASK-03 | NFR-08 |
| 10 | `webapp/src/test/setup.ts` | Create | TASK-03 | NFR-08 |
| 11 | `webapp/src/test/runner.test.ts` | Create | TASK-03 | NFR-08 |
| 12 | `backend/database/migrations/0001_01_01_000000_create_users_table.php` | Modify | TASK-04 | FR-14 |
| 13 | `backend/tests/Feature/Auth/UsersSchemaTest.php` | Create | TASK-04 | FR-14 |
| 14 | `backend/app/Models/User.php` | Modify | TASK-05 | FR-14 |
| 15 | `backend/database/factories/UserFactory.php` | Modify | TASK-05 | FR-14 |
| 16 | `backend/database/seeders/DatabaseSeeder.php` | Modify | TASK-05 | FR-14 |
| 17 | `backend/tests/Unit/UserModelTest.php` | Create | TASK-05 | FR-14 |
| 18 | `backend/app/Http/Responses/ApiResponse.php` | Create | TASK-06 | FR-02 |
| 19 | `backend/app/Exceptions/ApiException.php` | Create | TASK-06 | FR-02 |
| 20 | `backend/app/Http/Middleware/AssignRequestId.php` | Create | TASK-06 | FR-02 |
| 21 | `backend/bootstrap/app.php` | Modify | TASK-06, TASK-07, TASK-08 | FR-02, FR-09, FR-07 |
| 22 | `backend/tests/Unit/ApiResponseTest.php` | Create | TASK-06 | FR-02 |
| 23 | `backend/tests/Feature/Api/ApiEnvelopeTest.php` | Create | TASK-06 | FR-02 |
| 24 | `backend/config/cors.php` | Modify | TASK-07 | FR-09 |
| 25 | `backend/config/sanctum.php` | Modify | TASK-07 | FR-09 |
| 26 | `backend/.env.example` | Modify | TASK-07 | FR-09 |
| 27 | `backend/tests/Feature/Api/CorsTest.php` | Create | TASK-07 | FR-09 |
| 28 | `backend/app/Http/Middleware/EnsureAccountIsActive.php` | Create | TASK-08 | FR-07 |
| 29 | `backend/tests/Feature/Auth/AccountActiveMiddlewareTest.php` | Create | TASK-08 | FR-07 |
| 30 | `backend/app/Providers/AppServiceProvider.php` | Modify | TASK-09 | FR-08 |
| 31 | `backend/tests/Feature/Auth/AuthRateLimitersTest.php` | Create | TASK-09 | FR-08 |
| 32 | `backend/app/Handlers/Handler.php` | Create | TASK-10 | FR-03 |
| 33 | `backend/app/Handlers/Auth/RegisterHandler.php` | Create | TASK-10 | FR-03 |
| 34 | `backend/app/Http/Requests/RegisterRequest.php` | Create | TASK-10 | FR-03 |
| 35 | `backend/app/Http/Controllers/Auth/AuthController.php` | Create | TASK-10 | FR-03 |
| 36 | `backend/routes/api.php` | Modify | TASK-10 | FR-01 |
| 37 | `backend/routes/api/auth.php` | Create | TASK-10 | FR-01, FR-03 |
| 38 | `backend/tests/Feature/Auth/RegisterEndpointTest.php` | Create | TASK-10 | FR-03 |
| 39 | `backend/tests/Feature/Auth/RegisterHandlerTest.php` | Create | TASK-10 | FR-03 |
| 40 | `backend/app/Queries/Query.php` | Create | TASK-11 | FR-06 |
| 41 | `backend/app/Queries/Auth/GetCurrentUserQuery.php` | Create | TASK-11 | FR-06 |
| 42 | `backend/app/Http/Controllers/Auth/AuthController.php` | Modify | TASK-11, TASK-12, TASK-13 | FR-06, FR-04, FR-05 |
| 43 | `backend/routes/api/auth.php` | Modify | TASK-11, TASK-12, TASK-13 | FR-06, FR-04, FR-05 |
| 44 | `backend/tests/Unit/GetCurrentUserQueryTest.php` | Create | TASK-11 | FR-06 |
| 45 | `backend/tests/Feature/Auth/CurrentUserEndpointTest.php` | Create | TASK-11 | FR-06 |
| 46 | `backend/app/Http/Requests/LoginRequest.php` | Create | TASK-12 | FR-04 |
| 47 | `backend/app/Handlers/Auth/LoginHandler.php` | Create | TASK-12 | FR-04 |
| 48 | `backend/tests/Feature/Auth/LoginEndpointTest.php` | Create | TASK-12 | FR-04, FR-08 |
| 49 | `backend/app/Handlers/Auth/LogoutHandler.php` | Create | TASK-13 | FR-05 |
| 50 | `backend/tests/Feature/Auth/LogoutEndpointTest.php` | Create | TASK-13 | FR-05 |
| 51 | `webapp/src/types/index.ts` | Create | TASK-14 | FR-10 |
| 52 | `webapp/app/axios/axiosApiErrors.ts` | Create | TASK-14 | FR-10 |
| 53 | `webapp/app/axios/axiosInterceptors.ts` | Create | TASK-14 | FR-10 |
| 54 | `webapp/app/axios/axiosInstance.ts` | Create | TASK-14 | FR-10 |
| 55 | `webapp/app/axios/http.ts` | Create | TASK-14 | FR-10 |
| 56 | `webapp/app/axios/axiosApiErrors.test.ts` | Create | TASK-14 | FR-10 |
| 57 | `webapp/app/axios/http.test.ts` | Create | TASK-14 | FR-10 |
| 58 | `webapp/src/components/ui/Button.tsx` | Create | TASK-15 | FR-15 |
| 59 | `webapp/src/components/ui/Input.tsx` | Create | TASK-15 | FR-15 |
| 60 | `webapp/src/components/ui/Alert.tsx` | Create | TASK-15 | FR-15 |
| 61 | `webapp/src/components/ui/index.ts` | Create | TASK-15 | FR-15 |
| 62 | `webapp/src/components/ui/ui.test.tsx` | Create | TASK-15 | FR-15 |
| 63 | `webapp/src/module/auth/api/auth.api.ts` | Create | TASK-16 | FR-13 |
| 64 | `webapp/src/module/auth/api/auth.api.test.ts` | Create | TASK-16 | FR-13 |
| 65 | `webapp/src/module/auth/context/AuthContext.tsx` | Create | TASK-17 | FR-13 |
| 66 | `webapp/src/module/auth/context/AuthContext.test.tsx` | Create | TASK-17 | FR-13 |
| 67 | `webapp/src/module/auth/guards/LoadingScreen.tsx` | Create | TASK-18 | FR-13 |
| 68 | `webapp/src/module/auth/guards/AuthGuard.tsx` | Create | TASK-18 | FR-13 |
| 69 | `webapp/src/module/auth/guards/GuestGuard.tsx` | Create | TASK-18 | FR-13 |
| 70 | `webapp/src/module/auth/guards/guards.test.tsx` | Create | TASK-18 | FR-13 |
| 71 | `webapp/src/module/auth/pages/LoginPage.tsx` | Create | TASK-19 | FR-12 |
| 72 | `webapp/src/module/auth/pages/LoginPage.test.tsx` | Create | TASK-19 | FR-12 |
| 73 | `webapp/src/module/auth/pages/RegisterPage.tsx` | Create | TASK-20 | FR-11 |
| 74 | `webapp/src/module/auth/pages/RegisterPage.test.tsx` | Create | TASK-20 | FR-11 |
| 75 | `webapp/src/module/home/pages/HomePage.tsx` | Create | TASK-21 | FR-13 |
| 76 | `webapp/src/module/auth/route/auth.routes.tsx` | Create | TASK-21 | FR-13 |
| 77 | `webapp/src/module/home/route/home.routes.tsx` | Create | TASK-21 | FR-13 |
| 78 | `webapp/app/routes.tsx` | Create | TASK-21 | FR-13 |
| 79 | `webapp/src/App.tsx` | Modify | TASK-21 | FR-13 |
| 80 | `webapp/src/module/home/pages/HomePage.test.tsx` | Create | TASK-21 | FR-13 |
| 81 | `webapp/app/routes.test.tsx` | Create | TASK-21 | FR-13 |
| 82 | `backend/tests/Feature/Api/RouteMapTest.php` | Create | TASK-22 | FR-01 |
| 83 | `backend/tests/Feature/Auth/AuthFlowTest.php` | Create | TASK-22 | FR-04, FR-05 |
| 84 | `backend/app/Models/User.php` | Modify | TASK-24 | FR-14, FR-16 |
| 85 | `backend/tests/Unit/UserModelTest.php` | Modify | TASK-24 | FR-14, FR-16 |
| 86 | `backend/tests/Unit/GetCurrentUserQueryTest.php` | Modify | TASK-24 | FR-06, FR-16 |
| 87 | `backend/tests/Feature/Auth/CurrentUserEndpointTest.php` | Modify | TASK-24 | FR-06 |
| 88 | `backend/tests/Feature/Auth/RegisterEndpointTest.php` | Modify | TASK-24 | FR-03, FR-16 |
| 89 | `backend/tests/Feature/Auth/UsersSchemaTest.php` | Modify | TASK-24 | FR-14 |
| 90 | `backend/database/seeders/DatabaseSeeder.php` | Modify | TASK-25 | FR-16 |
| 91 | `backend/tests/Feature/Auth/DatabaseSeederTest.php` | Create | TASK-25 | FR-16 |
| 92 | `backend/tests/Feature/Auth/AdminAccessTest.php` | Modify | TASK-25, TASK-26 | FR-16 |
| 93 | `backend/app/Providers/AppServiceProvider.php` | Modify | TASK-26 | FR-16 |
| 94 | `backend/.env.example` | Modify | TASK-27 | FR-09 |
| 95 | `backend/config/cors.php` | Modify | TASK-27 | FR-09 |
| 96 | `backend/tests/Feature/Api/DevTopologyTest.php` | Create | TASK-27 | FR-09 |
| 97 | `webapp/.env.example` | Modify | TASK-28 | FR-10 |
| 98 | `webapp/app/axios/http.test.ts` | Modify | TASK-28 | FR-10 |
| 99 | `webapp/app/devTopology.test.ts` | Create | TASK-28 | FR-10 |
| 100 | `webapp/src/module/auth/guards/guards.test.tsx` | Modify | TASK-29 | FR-16 |
| 101 | `webapp/src/module/home/pages/HomePage.tsx` | Modify | TASK-30 | FR-17 |
| 102 | `webapp/src/module/home/pages/HomePage.test.tsx` | Modify | TASK-30 | FR-17 |

---

## 4. Phase 1 — Preparation

- **Goal:** Both apps can run a test and typecheck against the spec's conventions before any feature code exists.
- **Exit check:** `cd backend && php artisan test` exits `0`; `cd webapp && npm test && npm run typecheck` exits `0`.

- [x] **TASK-01 — Backend test base on PostgreSQL**
  - **Files:** `backend/phpunit.xml` (Modify), `backend/tests/Feature/DisposableDatabaseTestCase.php` (Create)
  - **Change:** In `phpunit.xml` remove the scaffold's sqlite `DB_*` entries and set `<env name="DB_CONNECTION" value="pgsql" force="true"/>`, `<env name="DB_DATABASE" value="kliq_test" force="true"/>`, `SESSION_DRIVER=array`, `CACHE_STORE=array`, `SESSION_COOKIE=kliq_session`, `SANCTUM_STATEFUL_DOMAINS=localhost:5173`, `CORS_ALLOWED_ORIGINS=http://localhost:5173`; keep the scaffold's `BCRYPT_ROUNDS=4`. `DisposableDatabaseTestCase` extends `Tests\TestCase`, uses `Illuminate\Foundation\Testing\RefreshDatabase`, and overrides `beforeRefreshingDatabase()` to call `markTestSkipped("Refusing to migrate '<name>': not a *_test database.")` unless `config('database.connections.'.config('database.default').'.database')` ends with `_test`.
  - **Test:** None — a base class and test environment keys have no behavior of their own; TASK-04's schema test proves them by running on this base class.
  - **Covers:** NFR-08
  - **Depends on:** None
  - **Done when:** `cd backend && php artisan test` exits `0` (the scaffold's example tests pass) and `grep -n sqlite backend/phpunit.xml` prints nothing.

- [x] **TASK-02 — Web build configuration**
  - **Files:** `webapp/package.json` (Modify), `webapp/vite.config.ts` (Modify), `webapp/tsconfig.app.json` (Modify), `webapp/src/index.css` (Modify), `webapp/.env.example` (Create)
  - **Change:** First read `webapp/package.json`: `react` must be 19.x, `react-router-dom` 7.x, `tailwindcss` 4.x, and `axios` and `@tailwindcss/vite` present; if any is missing or older, stop with `Specification clarification required: stack versions — <what is found>`. Add the script `"typecheck": "tsc -b"`. `vite.config.ts`: plugins `react()` and `tailwindcss()` (from `@tailwindcss/vite`), `resolve.alias` `'@'` → the `webapp/` directory, `server: { port: 5173, strictPort: true }`. `tsconfig.app.json`: add `"paths": { "@/*": ["./*"] }` and set `include` to `["src", "app"]`. `src/index.css`: replace the scaffold styles with `@import "tailwindcss";` and an `@theme` block defining `--color-brand: #7C3AED`, `--color-midnight: #080A12`, `--color-focus: #38BDF8`. `.env.example`: `VITE_API_BASE_URL=http://localhost:8000`.
  - **Test:** None — configuration without behavior; proved by `npm run typecheck`, `npm run build`, and TASK-03's first test through the same alias.
  - **Covers:** FR-10, FR-15, NFR-07
  - **Depends on:** None
  - **Done when:** `cd webapp && npm run typecheck` and `npm run build` exit `0` (the full build is allowed here: `vite.config.ts` and `package.json` changed).

- [x] **TASK-03 — Web test runner (Vitest + Testing Library)**
  - **Files:** `webapp/package.json` (Modify), `webapp/vitest.config.ts` (Create), `webapp/tsconfig.node.json` (Modify), `webapp/src/test/setup.ts` (Create), `webapp/src/test/runner.test.ts` (Create)
  - **Change:** Dev dependencies only: `npm install -D vitest @testing-library/react @testing-library/jest-dom jsdom` (npm, because the scaffold has `package-lock.json`); add the script `"test": "vitest run"`. `vitest.config.ts`: the same React plugin that `vite.config.ts` imports, the same `'@'` alias as `vite.config.ts`, `test: { environment: 'jsdom', setupFiles: ['./src/test/setup.ts'], include: ['src/**/*.test.{ts,tsx}', 'app/**/*.test.{ts,tsx}'] }`; no Tailwind plugin. `tsconfig.node.json`: add `vitest.config.ts` to `include`. `setup.ts`: `import '@testing-library/jest-dom/vitest'` and `afterEach(() => cleanup())` with `afterEach` from `vitest` and `cleanup` from `@testing-library/react`. If the install fails, restore `package.json` and `package-lock.json` to their previous state and list the install as a command for the user (`testing.md`).
  - **Test:** `webapp/src/test/runner.test.ts` — sets `document.body.innerHTML` to `<p>ok</p>` and asserts `screen.getByText('ok')` satisfies `toBeInTheDocument()`, proving jsdom and jest-dom load.
  - **Covers:** NFR-08, AC-65
  - **Depends on:** TASK-02
  - **Done when:** `cd webapp && npm test` exits `0` and lists `runner.test.ts` as passed.

---

## 5. Phase 2 — Backend

- **Goal:** The four endpoints, the envelope, the account-status gate, rate limits, CORS and the `users` table exist and pass their tests.
- **Exit check:** `cd backend && php artisan test` exits `0`; `php artisan route:list --path=api/v1` lists `v1.auth.register`, `v1.auth.login`, `v1.auth.logout`, `v1.auth.user`; `php -l` passes on every PHP file written.

- [x] **TASK-04 — `users` migration**
  - **Files:** `backend/database/migrations/0001_01_01_000000_create_users_table.php` (Modify), `backend/tests/Feature/Auth/UsersSchemaTest.php` (Create)
  - **Change:** Verify the file name first; if the scaffold names it differently, edit the migration that creates `users`. In `up()` replace the `users` block with `$table->id(); $table->string('username', 30)->unique(); $table->string('email', 255)->unique(); $table->string('password'); $table->string('status', 30)->default('active')->index(); $table->timestamp('email_verified_at')->nullable(); $table->timestamp('last_login_at')->nullable(); $table->timestamps(); $table->softDeletes();`. Leave the `password_reset_tokens` block, the `sessions` block and `down()` as scaffolded (D-09).
  - **Test:** `backend/tests/Feature/Auth/UsersSchemaTest.php` — asserts the exact column list, nullable flags, `status` default `active`, the unique indexes on `email` and `username`, the index on `status`, absence of `name` and `remember_token`, and the existence of `sessions`, `password_reset_tokens`, `personal_access_tokens` (`Schema::getColumnListing`, `getColumns`, `getIndexes`, `hasTable`).
  - **Covers:** FR-14, NFR-05, AC-01, AC-02
  - **Depends on:** TASK-01
  - **Done when:** `cd backend && php artisan test --filter UsersSchemaTest` passes on `kliq_test`.

- [x] **TASK-05 — `User` model, factory, seeder**
  - **Files:** `backend/app/Models/User.php` (Modify), `backend/database/factories/UserFactory.php` (Modify), `backend/database/seeders/DatabaseSeeder.php` (Modify), `backend/tests/Unit/UserModelTest.php` (Create)
  - **Change:** `User`: traits `HasApiTokens`, `HasFactory`, `Notifiable`, `SoftDeletes`; constants `STATUS_ACTIVE = 'active'`, `STATUS_INACTIVE = 'inactive'`, `STATUS_PENDING_VERIFICATION = 'pending_verification'`, `STATUS_SUSPENDED = 'suspended'`, `STATUS_DELETED = 'deleted'`; `$fillable = ['username', 'email', 'password', 'status']`; `$hidden = ['password']`; casts `email_verified_at` and `last_login_at` as `datetime`, `password` as `hashed`. `UserFactory::definition()`: `username` = `Str::lower(fake()->unique()->lexify('user_????????'))`, `email` = `fake()->unique()->safeEmail()`, `email_verified_at` = `now()`, `password` = `static::$password ??= 'password'`, `status` = `User::STATUS_ACTIVE`; remove `name` and `remember_token`. `DatabaseSeeder::run()`: remove the scaffold user creation; the method creates no row (spec §8 Database, seed).
  - **Test:** `backend/tests/Unit/UserModelTest.php` — extends `Tests\TestCase`, no database: hidden, casts, fillable, `SoftDeletes` use, the five constants.
  - **Covers:** FR-14, AC-03
  - **Depends on:** TASK-04
  - **Done when:** `php artisan test --filter UserModelTest` passes; `php -l` is clean on the three modified files; `grep -n "'name'" backend/database/factories/UserFactory.php backend/database/seeders/DatabaseSeeder.php` prints nothing.

- [x] **TASK-06 — Envelope, exceptions, request ID**
  - **Files:** `backend/app/Http/Responses/ApiResponse.php` (Create), `backend/app/Exceptions/ApiException.php` (Create), `backend/app/Http/Middleware/AssignRequestId.php` (Create), `backend/bootstrap/app.php` (Modify), `backend/tests/Unit/ApiResponseTest.php` (Create), `backend/tests/Feature/Api/ApiEnvelopeTest.php` (Create)
  - **Change:** `ApiResponse` (static): `success(mixed $data = null, string $message = 'Operation completed successfully.', int $status = 200): JsonResponse` → `{success: true, message, data}`; `error(Request $request, int $status, string $code, string $message, array $errors = [], array $headers = []): JsonResponse` → `{success: false, message, error_code, [errors only when non-empty], request_id}` plus header `X-Request-Id`, where `request_id` is the request attribute `request_id` or, when absent, a new `req_` + lower-case ULID; `fromThrowable(Throwable $e, Request $request): JsonResponse` implements the spec §8 Error table (`ApiException` → its own values; `ValidationException` → 422 with `$e->errors()`; `AuthenticationException` → 401; `HttpExceptionInterface` by status 403, 404, 405, 419, 429 keeping `$e->getHeaders()`, other below 500 → `HTTP_ERROR`; everything else → 500 `SERVER_ERROR` with the fixed message). `ApiException extends RuntimeException` with `__construct(string $message, public readonly string $errorCode, public readonly int $status)`. `AssignRequestId::handle`: set attribute `request_id` to `'req_'.Str::lower((string) Str::ulid())` and add `X-Request-Id` to the response. `bootstrap/app.php`: in `withMiddleware` call `$middleware->api(prepend: [AssignRequestId::class])`; in `withExceptions` call `$exceptions->render(fn (Throwable $e, Request $request) => $request->is('api/*') ? ApiResponse::fromThrowable($e, $request) : null)`.
  - **Test:** `backend/tests/Unit/ApiResponseTest.php` (extends `Tests\TestCase`) — success key set, error key set with and without `errors`, `request_id` pattern and header. `backend/tests/Feature/Api/ApiEnvelopeTest.php` (extends `Tests\TestCase`, no database; registers its own routes under `api/v1/__test/` inside the test) — `GET /api/v1/nope` → 404 shape; a throwing route per exception (`AuthorizationException` 403, `TokenMismatchException` 419, `RuntimeException('secret detail')` 500 with `app.debug` true and false and no leak, `ApiException` 409); `request_id` equals `X-Request-Id`.
  - **Covers:** FR-02, AC-07, AC-11, AC-12, AC-13, AC-14, AC-15
  - **Depends on:** TASK-01
  - **Done when:** `php artisan test --filter "ApiResponseTest|ApiEnvelopeTest"` passes.

- [x] **TASK-07 — Sanctum stateful mode, CORS, session environment**
  - **Files:** `backend/bootstrap/app.php` (Modify), `backend/config/cors.php` (Modify), `backend/config/sanctum.php` (Modify), `backend/.env.example` (Modify), `backend/tests/Feature/Api/CorsTest.php` (Create)
  - **Change:** `bootstrap/app.php`: add `$middleware->statefulApi();` in `withMiddleware`. `config/cors.php`: `paths` `['api/*', 'sanctum/csrf-cookie']`; `allowed_methods` `['*']`; `allowed_origins` `array_values(array_filter(array_map('trim', explode(',', (string) env('CORS_ALLOWED_ORIGINS', 'http://localhost:5173')))))`; `allowed_headers` `['Accept', 'Content-Type', 'X-Requested-With', 'X-XSRF-TOKEN', 'Authorization']`; `exposed_headers` `['X-Request-Id', 'Retry-After']`; `max_age` `0`; `supports_credentials` `true`. `config/sanctum.php`: `'expiration' => (int) env('SANCTUM_TOKEN_EXPIRATION', 43200)`. `.env.example`: set every key listed in spec §14 Config / environment with the values given there.
  - **Test:** `backend/tests/Feature/Api/CorsTest.php` (extends `Tests\TestCase`, no database) — allowed-origin preflight headers, disallowed-origin preflight without `Access-Control-Allow-Origin`, `GET /sanctum/csrf-cookie` with `Origin` returns 204 with an `XSRF-TOKEN` cookie and the CORS header, and the five config values of AC-50.
  - **Covers:** FR-09, AC-47, AC-48, AC-49, AC-50, AC-51
  - **Depends on:** TASK-06
  - **Done when:** `php artisan test --filter CorsTest` passes, and `for k in APP_URL FRONTEND_URL DB_CONNECTION DB_DATABASE SESSION_DRIVER SESSION_LIFETIME SESSION_COOKIE SESSION_DOMAIN SESSION_SAME_SITE SESSION_SECURE_COOKIE SANCTUM_STATEFUL_DOMAINS SANCTUM_TOKEN_EXPIRATION CORS_ALLOWED_ORIGINS; do grep -q "^$k=" backend/.env.example || echo "missing $k"; done` prints nothing.

- [x] **TASK-08 — `EnsureAccountIsActive` middleware**
  - **Files:** `backend/app/Http/Middleware/EnsureAccountIsActive.php` (Create), `backend/bootstrap/app.php` (Modify), `backend/tests/Feature/Auth/AccountActiveMiddlewareTest.php` (Create)
  - **Change:** `handle(Request $request, Closure $next)`: when `$request->user()?->status !== User::STATUS_ACTIVE`, throw `new ApiException('This account is not active.', 'ACCOUNT_NOT_ACTIVE', 403)`; otherwise `$next($request)`. In `bootstrap/app.php` register `$middleware->alias(['account.active' => EnsureAccountIsActive::class])`.
  - **Test:** `backend/tests/Feature/Auth/AccountActiveMiddlewareTest.php` — registers a test route `api/v1/__test/protected` behind `auth:sanctum` and `account.active`; with `Sanctum::actingAs` for one user per status asserts `200` for `active` and `403` `ACCOUNT_NOT_ACTIVE` with the fixed message for `inactive`, `pending_verification`, `suspended`, `deleted`.
  - **Covers:** FR-07, AC-42
  - **Depends on:** TASK-05, TASK-06, TASK-07
  - **Done when:** `php artisan test --filter AccountActiveMiddlewareTest` passes.

- [x] **TASK-09 — Auth rate limiters**
  - **Files:** `backend/app/Providers/AppServiceProvider.php` (Modify), `backend/tests/Feature/Auth/AuthRateLimitersTest.php` (Create)
  - **Change:** In `boot()` define `RateLimiter::for('auth-login', fn (Request $request) => [Limit::perMinute(5)->by(Str::lower(trim((string) $request->input('email'))).'|'.$request->ip()), Limit::perMinute(20)->by($request->ip())])` and `RateLimiter::for('auth-register', fn (Request $request) => Limit::perMinute(5)->by($request->ip()))` (D-10, A-12).
  - **Test:** `backend/tests/Feature/Auth/AuthRateLimitersTest.php` (extends `Tests\TestCase`, no database) — calls `RateLimiter::limiter('auth-login')` and `('auth-register')` with a request whose email is ` User@Example.com `, asserts the limit counts (2 and 1), `maxAttempts` (5, 20, 5), decay of 60 seconds, and the keys of AC-46.
  - **Covers:** FR-08, NFR-06, AC-46
  - **Depends on:** TASK-01
  - **Done when:** `php artisan test --filter AuthRateLimitersTest` passes.

- [x] **TASK-10 — Registration**
  - **Files:** `backend/app/Handlers/Handler.php` (Create), `backend/app/Handlers/Auth/RegisterHandler.php` (Create), `backend/app/Http/Requests/RegisterRequest.php` (Create), `backend/app/Http/Controllers/Auth/AuthController.php` (Create), `backend/routes/api.php` (Modify), `backend/routes/api/auth.php` (Create), `backend/tests/Feature/Auth/RegisterEndpointTest.php` (Create), `backend/tests/Feature/Auth/RegisterHandlerTest.php` (Create)
  - **Change:** `Handler`: `namespace App\Handlers; abstract class Handler {}`. `RegisterRequest`: `authorize()` returns `true`; `prepareForValidation()` merges `username` and `email` as `Str::lower(trim(...))` when they are strings; rules `username` `['required','string','min:3','max:30','regex:/^[a-z0-9_]+$/','unique:users,username']`, `email` `['required','string','email:rfc','max:255','unique:users,email']`, `password` `['required','string','min:8','max:72','confirmed']`; `messages()` `email.unique` = "This email is already registered.", `username.unique` = "This username is already taken.". `RegisterHandler::execute(array $params): User`: `DB::transaction` around `User::create(['username' => …, 'email' => …, 'password' => <plain>, 'status' => User::STATUS_ACTIVE])` (no `Hash::make`: the cast hashes it); a `UniqueConstraintViolationException` raised by the transaction becomes `ApiException('The email or username is already registered.', 'CONFLICT', 409)`. `AuthController::register(RegisterRequest $request)`: `ApiResponse::success(['user' => $user->only(['id', 'username'])], 'Account created successfully.', 201)`; the controller extends `App\Http\Controllers\Controller` and has no `try/catch` (D-03). `routes/api.php`: replace the scaffold body with `Route::prefix('v1')->name('v1.')->group(function () { Route::prefix('auth')->name('auth.')->group(base_path('routes/api/auth.php')); });`. `routes/api/auth.php`: imports `AuthController` and `Route`; `Route::post('/register', [AuthController::class, 'register'])->middleware('throttle:auth-register')->name('register');`.
  - **Test:** `backend/tests/Feature/Auth/RegisterEndpointTest.php` — `201` shape and row (AC-06, AC-16), normalization (AC-17), duplicate email and username in both cases (AC-18, AC-19), the validation matrix (AC-20), empty body (AC-09), no plaintext and `$2y$` hash (AC-21), no `token` key in `data` (AC-22; the cookie-replay `401` on `GET /api/v1/auth/user` is asserted in TASK-22, because that route is added in TASK-11), mass assignment of `status`, `id`, `email_verified_at` (AC-23), double submit (AC-25), sixth request `429` with `Retry-After` after `RateLimiter::clear` (AC-45). `backend/tests/Feature/Auth/RegisterHandlerTest.php` — `RegisterHandler::execute` with an existing email throws `ApiException` with status 409 and code `CONFLICT`, `users` keeps 1 row (AC-24).
  - **Covers:** FR-01, FR-03, AC-06, AC-09, AC-16 to AC-25, AC-45
  - **Depends on:** TASK-05, TASK-06, TASK-07, TASK-09
  - **Done when:** `php artisan test --filter "RegisterEndpointTest|RegisterHandlerTest"` passes and `php artisan route:list --path=api/v1` lists `v1.auth.register`.

- [x] **TASK-11 — Current user**
  - **Files:** `backend/app/Queries/Query.php` (Create), `backend/app/Queries/Auth/GetCurrentUserQuery.php` (Create), `backend/app/Http/Controllers/Auth/AuthController.php` (Modify), `backend/routes/api/auth.php` (Modify), `backend/tests/Unit/GetCurrentUserQueryTest.php` (Create), `backend/tests/Feature/Auth/CurrentUserEndpointTest.php` (Create)
  - **Change:** `Query`: `namespace App\Queries; abstract class Query {}`. `GetCurrentUserQuery::execute(User $user): array` returns `['id', 'username', 'email', 'status', 'email_verified_at' => $user->email_verified_at?->toIso8601String(), 'created_at' => $user->created_at?->toIso8601String()]`. `AuthController::user(Request $request)`: `ApiResponse::success(['user' => GetCurrentUserQuery::execute($request->user())], 'Current user retrieved successfully.')`. `routes/api/auth.php`: add `Route::middleware('auth:sanctum')->group(function () { Route::get('/user', [AuthController::class, 'user'])->middleware('account.active')->name('user'); });`.
  - **Test:** `backend/tests/Unit/GetCurrentUserQueryTest.php` (extends `Tests\TestCase`, no database) — six keys, ISO-8601 `created_at`, null `email_verified_at`, zero queries (`DB::listen` counter). `backend/tests/Feature/Auth/CurrentUserEndpointTest.php` — `401` envelope without credentials (AC-10); `200` payload, message and no `password` key for a token user (AC-40).
  - **Covers:** FR-06, AC-10, AC-40, AC-41
  - **Depends on:** TASK-08, TASK-10
  - **Done when:** `php artisan test --filter "GetCurrentUserQueryTest|CurrentUserEndpointTest"` passes.

- [x] **TASK-12 — Login**
  - **Files:** `backend/app/Http/Requests/LoginRequest.php` (Create), `backend/app/Handlers/Auth/LoginHandler.php` (Create), `backend/app/Http/Controllers/Auth/AuthController.php` (Modify), `backend/routes/api/auth.php` (Modify), `backend/tests/Feature/Auth/LoginEndpointTest.php` (Create)
  - **Change:** `LoginRequest`: `prepareForValidation()` merges `email` as `Str::lower(trim(...))`; rules `email` `['required','string','email:rfc','max:255']`, `password` `['required','string','max:255']`, `device_name` `[Rule::requiredIf(fn () => ! $this->hasSession()), 'nullable', 'string', 'max:100']`. `LoginHandler::execute(array $params): array`: `User::where('email', $params['email'])->first()` (soft-deleted users are excluded by the scope); compare with `Hash::check($params['password'], $user?->password ?? self::dummyHash())`, where `dummyHash()` returns a static hash made once per process with `Hash::make(Str::random(32))`; no user or a failed check → `ApiException('The provided credentials are incorrect.', 'INVALID_CREDENTIALS', 401)`; `status !== User::STATUS_ACTIVE` → `ApiException('This account is not active.', 'ACCOUNT_NOT_ACTIVE', 403)`; then `$user->forceFill(['last_login_at' => now()])->save()`; when `$params['device_name'] ?? null` is filled → `$token = $user->createToken($params['device_name'], ['*'], now()->addMinutes((int) config('sanctum.expiration')))->plainTextToken`; otherwise `Auth::guard('web')->login($user)` and `session()->regenerate()`; return `['user' => GetCurrentUserQuery::execute($user)]` plus `'token' => $token` only in token mode. `AuthController::login(LoginRequest $request)`: `ApiResponse::success(LoginHandler::execute($request->validated()), 'Logged in successfully.')`. `routes/api/auth.php`: add `Route::post('/login', [AuthController::class, 'login'])->middleware('throttle:auth-login')->name('login');` in the public section.
  - **Test:** `backend/tests/Feature/Auth/LoginEndpointTest.php` — `PUT /api/v1/auth/login` → 405 (AC-08); session mode with `Origin: http://localhost:5173`: shape, cookie `kliq_session` `HttpOnly` and `SameSite=Lax`, `last_login_at`, cookie replay on `GET /api/v1/auth/user` (AC-26); token mode: token row, `PersonalAccessToken::findToken`, `expires_at`, bearer call (AC-27); uniform `401` (AC-28); `403` per status, no token, `last_login_at` unchanged, wrong password `401` (AC-29); soft-deleted `401` (AC-30); the validation matrix (AC-31); stateful plus `device_name` gives a token and no cookie (AC-32); email normalization (AC-33); `Hash::check` spied once for an unknown email (AC-34); one SELECT and one UPDATE on `users` in both modes through `DB::getQueryLog()` (AC-35); fifth and sixth attempt, other email not blocked (AC-43); 20 and 21 emails from one IP (AC-44). Each test clears the limiter first.
  - **Covers:** FR-04, FR-08, AC-08, AC-26 to AC-35, AC-43, AC-44
  - **Depends on:** TASK-09, TASK-10, TASK-11
  - **Done when:** `php artisan test --filter LoginEndpointTest` passes.

- [x] **TASK-13 — Logout**
  - **Files:** `backend/app/Handlers/Auth/LogoutHandler.php` (Create), `backend/app/Http/Controllers/Auth/AuthController.php` (Modify), `backend/routes/api/auth.php` (Modify), `backend/tests/Feature/Auth/LogoutEndpointTest.php` (Create)
  - **Change:** `LogoutHandler::execute(array $params): void`: `$token = $params['user']->currentAccessToken()`; if it is a `Laravel\Sanctum\PersonalAccessToken`, `$token->delete()`; otherwise `Auth::guard('web')->logout()`, `session()->invalidate()`, `session()->regenerateToken()`. `AuthController::logout(Request $request)`: `LogoutHandler::execute(['user' => $request->user()])` then `ApiResponse::success(null, 'Logged out successfully.')`. `routes/api/auth.php`: inside the `auth:sanctum` group, before `/user`, add `Route::post('/logout', [AuthController::class, 'logout'])->name('logout');` (no `account.active`).
  - **Test:** `backend/tests/Feature/Auth/LogoutEndpointTest.php` — two tokens A and B: logout with A deletes A only, A then `401`, B `200`, calling `$this->app['auth']->forgetGuards()` between requests (AC-36); session cookie logout then replay `401` (AC-37); no credentials and a revoked token `401` (AC-38); a `suspended` user's token can log out (AC-39).
  - **Covers:** FR-05, AC-36, AC-37, AC-38, AC-39
  - **Depends on:** TASK-11, TASK-12
  - **Done when:** `php artisan test --filter LogoutEndpointTest` passes.

- [x] **TASK-24 — Role contract: `role` not mass-assignable, role assertions (v1.1)**
  - **Files:** `backend/app/Models/User.php` (Modify), `backend/tests/Unit/UserModelTest.php` (Modify), `backend/tests/Unit/GetCurrentUserQueryTest.php` (Modify), `backend/tests/Feature/Auth/CurrentUserEndpointTest.php` (Modify), `backend/tests/Feature/Auth/RegisterEndpointTest.php` (Modify), `backend/tests/Feature/Auth/UsersSchemaTest.php` (Modify)
  - **Change:** `User::$fillable` becomes `['username', 'email', 'password', 'status']` (remove `'role'`; D-21). `GetCurrentUserQuery` already returns the eight keys of FR-06: no change. Factories are unguarded, so `User::factory()->admin()` keeps working; any test that sets a role on `new User([...])` switches to `forceFill(['role' => …])`.
  - **Test:** `UserModelTest` — fillable sorted equals `['email','password','status','username']`; `ROLE_USER` / `ROLE_ADMIN`; `isAdmin()` on `(new User)->forceFill(['role' => 'user'])` is `false`, with `'admin'` `true` (AC-03). `GetCurrentUserQueryTest` — add the `admin` case: eight keys, `role` `admin`, `is_admin` `true` (AC-41). `CurrentUserEndpointTest` — `data.user` keys are exactly the eight of AC-26, with `role` `user`, `is_admin` `false` (AC-40). `RegisterEndpointTest` — the AC-23 payload adds `'role' => 'admin'`, and the stored row has `role` `user`. `UsersSchemaTest` — a non-unique index on `role` (AC-02).
  - **Covers:** FR-06, FR-14, FR-16, AC-02, AC-03, AC-23, AC-40, AC-41
  - **Depends on:** TASK-05, TASK-11
  - **Done when:** `cd backend && php artisan test --filter "UserModelTest|GetCurrentUserQueryTest|CurrentUserEndpointTest|RegisterEndpointTest|UsersSchemaTest"` passes and `grep -n "'role'" backend/app/Models/User.php` prints nothing.

- [x] **TASK-25 — Seeder creates no row (v1.1)**
  - **Files:** `backend/database/seeders/DatabaseSeeder.php` (Modify), `backend/tests/Feature/Auth/DatabaseSeederTest.php` (Create), `backend/tests/Feature/Auth/AdminAccessTest.php` (Modify)
  - **Change:** `DatabaseSeeder::run()` creates no row: remove the `User::updateOrCreate(...)` call and the now-unused `User` import (D-21). Delete `AdminAccessTest::test_softdev_account_seeded_with_admin_rights` and its `DatabaseSeeder` import. Also closes the backend half of verify v2 Finding #1.
  - **Test:** `DatabaseSeederTest` (extends `DisposableDatabaseTestCase`): `$this->seed()`, then `assertDatabaseCount('users', 0)` (AC-68).
  - **Covers:** FR-16, AC-68
  - **Depends on:** TASK-24
  - **Done when:** `php artisan test --filter "DatabaseSeederTest|AdminAccessTest"` passes and `grep -rniE "softdev|admin123" backend/app backend/database backend/routes` prints nothing.

- [x] **TASK-26 — Admin middleware is the only enforcement; no Gate (v1.1)**
  - **Files:** `backend/app/Providers/AppServiceProvider.php` (Modify), `backend/tests/Feature/Auth/AdminAccessTest.php` (Modify)
  - **Change:** In `AppServiceProvider::boot()`, delete the `Gate::define('access-admin', …)` block and the `Gate` and `User` imports it alone uses (D-20). `EnsureUserIsAdmin` stays as it is (FR-16). In `AdminAccessTest`, delete `test_access_admin_gate_evaluates_correctly` and the `Gate` import. The setUp test route (`auth:sanctum`, `account.active`, `admin`) stays.
  - **Test:** `AdminAccessTest` — per AC-67, with bearer tokens from `createToken`: a `user` gets `403` with `error_code` `FORBIDDEN_ADMIN_ACCESS` and `message` "Access denied. Administrator privileges required."; an `admin` gets `200`; no credentials get `401` `UNAUTHENTICATED`.
  - **Covers:** FR-16, AC-67, EC-18
  - **Depends on:** TASK-25
  - **Done when:** `php artisan test --filter AdminAccessTest` passes and `grep -rnE "access-admin|Gate::" backend/app` prints nothing.

- [x] **TASK-27 — Dev topology, backend config (v1.1)**
  - **Files:** `backend/.env.example` (Modify), `backend/config/cors.php` (Modify), `backend/tests/Feature/Api/DevTopologyTest.php` (Create)
  - **Change:** `.env.example`: `APP_URL=http://kliq.test`, `FRONTEND_URL=http://localhost:3010`, `SANCTUM_STATEFUL_DOMAINS=localhost:3010`, `CORS_ALLOWED_ORIGINS=http://localhost:3010` (spec §14, D-22). `config/cors.php:22`: default `'http://localhost:3010'`. `phpunit.xml` keeps its own `localhost:5173` test origin. Also closes the backend half of verify v2 Finding #6 under spec v1.1.
  - **Test:** `DevTopologyTest` (extends `DisposableDatabaseTestCase`): parse `base_path('.env.example')` and assert the four values; then `config(['sanctum.stateful' => ['localhost:3010']])`, create an active user, and `withHeaders(['Origin' => 'http://localhost:3010'])->postJson('/api/v1/auth/login', ['email' => …, 'password' => …])` returns `200` and sets `kliq_session` (AC-72).
  - **Covers:** FR-09, AC-72, EC-21
  - **Depends on:** TASK-07, TASK-12
  - **Done when:** `php artisan test --filter "DevTopologyTest|CorsTest"` passes.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** The web app registers, logs in, restores the session, guards routes and logs out through the Phase 2 API.
- **Exit check:** `cd webapp && npm test && npm run typecheck && npm run lint` exit `0`.

- [x] **TASK-14 — Shared types and HTTP client**
  - **Files:** `webapp/src/types/index.ts` (Create), `webapp/app/axios/axiosApiErrors.ts` (Create), `webapp/app/axios/axiosInterceptors.ts` (Create), `webapp/app/axios/axiosInstance.ts` (Create), `webapp/app/axios/http.ts` (Create), `webapp/app/axios/axiosApiErrors.test.ts` (Create), `webapp/app/axios/http.test.ts` (Create)
  - **Change:** `types/index.ts` exports `ApiResponse<T>` (`{success: true; message: string; data: T}`), `ApiErrorBody`, `ApiError` (`{status: number; message: string; fields: Record<string, string[]>; original: unknown}`), `isApiError(value): value is ApiError`, `User` (`id: number; username: string; email: string; status: string; email_verified_at: string | null; created_at: string`), `LoginPayload` (`email`, `password`), `RegisterPayload` (`username`, `email`, `password`, `password_confirmation`). `axiosApiErrors.ts`: `AUTH_UNAUTHORIZED_EVENT = 'auth:unauthorized'`, `toApiError(error)` (status 0 and the fixed network message when there is no response), and `notifyIfSignedOut(error)` dispatching the event on 401, 419, and 403 with `error_code` `ACCOUNT_NOT_ACTIVE`, except for the URLs `/api/v1/auth/login`, `/api/v1/auth/register`, `/api/v1/auth/user`. `axiosInterceptors.ts`: `installInterceptors(instance)` adds the response-error interceptor that calls `notifyIfSignedOut` then rejects with `toApiError(error)`. `axiosInstance.ts`: `axios.create({ baseURL: import.meta.env.VITE_API_BASE_URL, withCredentials: true, withXSRFToken: true, headers: { Accept: 'application/json' } })`, then `installInterceptors`. `http.ts`: default export with generic `get`, `post`, `put`, `patch`, `delete` resolving to `response.data`.
  - **Test:** `webapp/app/axios/http.test.ts` — instance defaults (AC-52); a mocked adapter resolves the body and rejects `ApiError` for a 422 (AC-53). `webapp/app/axios/axiosApiErrors.test.ts` — network failure → status 0 (AC-54); the eight requests of AC-55 against an `auth:unauthorized` listener.
  - **Covers:** FR-10, AC-52, AC-53, AC-54, AC-55
  - **Depends on:** TASK-03
  - **Done when:** `cd webapp && npm test -- app/axios` passes and `npm run typecheck` exits `0`.

- [x] **TASK-15 — UI components**
  - **Files:** `webapp/src/components/ui/Button.tsx` (Create), `webapp/src/components/ui/Input.tsx` (Create), `webapp/src/components/ui/Alert.tsx` (Create), `webapp/src/components/ui/index.ts` (Create), `webapp/src/components/ui/ui.test.tsx` (Create)
  - **Change:** `Button`: native button props plus `loading?: boolean` (sets `disabled` and `aria-busy="true"`); classes `bg-brand text-white` with `hover:opacity-90`, `disabled:opacity-60`, `focus-visible:ring-2 focus-visible:ring-brand dark:focus-visible:ring-focus`, `transition duration-200`. `Input`: props `label`, `error?`, native input props; `useId()` for the input and error ids; label bound with `htmlFor`; with `error` sets `aria-invalid="true"` and `aria-describedby` to the error element id; classes with `dark:` counterparts (`border-slate-300 bg-white text-slate-900 dark:border-slate-600 dark:bg-midnight dark:text-white`, error `text-red-600 dark:text-red-400`). `Alert`: `role="alert"` with `border-red-300 bg-red-50 text-red-800 dark:border-red-800 dark:bg-red-950 dark:text-red-200`. `index.ts` re-exports the three.
  - **Test:** `webapp/src/components/ui/ui.test.tsx` — `Button loading` is disabled with `aria-busy="true"`; `Input` found by label text, `aria-invalid` and `aria-describedby` resolve to the error text; `Alert` has role `alert`.
  - **Covers:** FR-15, NFR-10, AC-56
  - **Depends on:** TASK-02, TASK-03
  - **Done when:** `cd webapp && npm test -- src/components/ui` passes.

- [x] **TASK-16 — `useAuthApi`**
  - **Files:** `webapp/src/module/auth/api/auth.api.ts` (Create), `webapp/src/module/auth/api/auth.api.test.ts` (Create)
  - **Change:** `export function useAuthApi()` returns `register(payload: RegisterPayload)` and `login(payload: LoginPayload)` (each first awaits `http.get<void>('/sanctum/csrf-cookie')`, then `http.post<ApiResponse<…>>('/api/v1/auth/register' | '/api/v1/auth/login', payload)`), `logout()` (`http.post<ApiResponse<null>>('/api/v1/auth/logout')`), `getUser()` (`http.get<ApiResponse<{ user: User }>>('/api/v1/auth/user')`). Imports `http` from `@/app/axios/http` and types from `@/src/types`.
  - **Test:** `webapp/src/module/auth/api/auth.api.test.ts` — `vi.mock('@/app/axios/http')`: call order (csrf first), URLs, payloads (no `device_name`), and the returned mocked bodies.
  - **Covers:** FR-13, AC-57
  - **Depends on:** TASK-14
  - **Done when:** `cd webapp && npm test -- src/module/auth/api` passes.

- [x] **TASK-17 — `AuthContext`**
  - **Files:** `webapp/src/module/auth/context/AuthContext.tsx` (Create), `webapp/src/module/auth/context/AuthContext.test.tsx` (Create)
  - **Change:** Exports `AuthProvider` and `useAuth`. State `{ user: User | null; status: 'loading' | 'authenticated' | 'unauthenticated' }`, starting `loading`. A mount effect calls `getUser()` (success → `authenticated` with `data.user`; any rejection → `unauthenticated`), guarded by a cancelled flag cleared in the cleanup. A second effect adds and removes a `window` listener for `auth:unauthorized` that sets `unauthenticated` with `user` null. `login(payload)` awaits `api.login` then stores `data.user` with `authenticated`; `register(payload)` awaits `api.register` and changes no state; `logout()` awaits `api.logout()` inside `try` and sets `unauthenticated` in `finally`. The api object is memoized with `useMemo`. `useAuth` throws outside the provider.
  - **Test:** `webapp/src/module/auth/context/AuthContext.test.tsx` — `vi.mock('../api/auth.api')`: the four transitions of AC-58.
  - **Covers:** FR-13, AC-58
  - **Depends on:** TASK-16
  - **Done when:** `cd webapp && npm test -- src/module/auth/context` passes.

- [x] **TASK-18 — Route guards**
  - **Files:** `webapp/src/module/auth/guards/LoadingScreen.tsx` (Create), `webapp/src/module/auth/guards/AuthGuard.tsx` (Create), `webapp/src/module/auth/guards/GuestGuard.tsx` (Create), `webapp/src/module/auth/guards/guards.test.tsx` (Create)
  - **Change:** `LoadingScreen` renders `<p role="status">Loading…</p>` centered with Tailwind classes that have `dark:` counterparts. `AuthGuard`: `loading` → `LoadingScreen`; `unauthenticated` → `<Navigate to="/login" replace />` whose `state` carries the current location as `from`; else `<Outlet />`. `GuestGuard`: `loading` → `LoadingScreen`; `authenticated` → `<Navigate to="/" replace />`; else `<Outlet />`.
  - **Test:** `webapp/src/module/auth/guards/guards.test.tsx` — `vi.mock` of `useAuth`, `createMemoryRouter`: AC-59's three cases.
  - **Covers:** FR-13, AC-59
  - **Depends on:** TASK-17
  - **Done when:** `cd webapp && npm test -- src/module/auth/guards` passes.

- [x] **TASK-19 — Login page**
  - **Files:** `webapp/src/module/auth/pages/LoginPage.tsx` (Create), `webapp/src/module/auth/pages/LoginPage.test.tsx` (Create)
  - **Change:** Form (`<form>` with `onSubmit`) using `Input`, `Button`, `Alert` from `@/src/components/ui`, `useAuth().login`, `useNavigate`, `useLocation`, `Link`. Heading "Log in to Kliq"; `Input` Email (`type="email"`, `autoComplete="email"`, `required`), `Input` Password (`type="password"`, `autoComplete="current-password"`, `required`); `Button` "Log in" with `loading` showing "Logging in…". Banner "Account created. Log in to continue." when `location.state?.registered`. On submit: `setPending(true)`, clear errors, `await login(values)`, then `navigate(location.state?.from?.pathname ?? '/', { replace: true })`; on rejection `isApiError(e)` → `setFieldErrors(e.fields)` and `setFormError` to `e.message` only when `fields` is empty, otherwise `setFormError('Something went wrong. Please try again.')`; `finally` `setPending(false)`. Values stay after an error. Link "Create an account" to `/register`. Page background `bg-slate-50 dark:bg-midnight`, card `bg-white border border-slate-200/60 dark:bg-slate-900 dark:border-slate-700`.
  - **Test:** `webapp/src/module/auth/pages/LoginPage.test.tsx` — `vi.mock` of `useAuth` inside a memory router: AC-60's cases (call with typed values, pending label and disabled, 401 alert text, 422 field error with `aria-invalid`, kept values, registered banner, success navigation).
  - **Covers:** FR-12, NFR-09, NFR-10, AC-60
  - **Depends on:** TASK-15, TASK-17
  - **Done when:** `cd webapp && npm test -- src/module/auth/pages/LoginPage` passes.

- [x] **TASK-20 — Register page**
  - **Files:** `webapp/src/module/auth/pages/RegisterPage.tsx` (Create), `webapp/src/module/auth/pages/RegisterPage.test.tsx` (Create)
  - **Change:** Same structure and styling as TASK-19. Heading "Create your Kliq account"; `Input` Username (`autoComplete="username"`, `required`, `minLength` 3, `maxLength` 30), Email, Password (`autoComplete="new-password"`, `required`, `minLength` 8, `maxLength` 72), Confirm password (`autoComplete="new-password"`, `required`); `Button` "Create account" with `loading` showing "Creating account…"; link "Already have an account? Log in" to `/login`. On submit: `await register({ username, email, password, password_confirmation })` then `navigate('/login', { replace: true, state: { registered: true } })`; error handling as TASK-19.
  - **Test:** `webapp/src/module/auth/pages/RegisterPage.test.tsx` — `vi.mock` of `useAuth`: AC-61's cases.
  - **Covers:** FR-11, NFR-09, NFR-10, AC-61
  - **Depends on:** TASK-15, TASK-17
  - **Done when:** `cd webapp && npm test -- src/module/auth/pages/RegisterPage` passes.

- [x] **TASK-21 — Home page, routes, app root**
  - **Files:** `webapp/src/module/home/pages/HomePage.tsx` (Create), `webapp/src/module/auth/route/auth.routes.tsx` (Create), `webapp/src/module/home/route/home.routes.tsx` (Create), `webapp/app/routes.tsx` (Create), `webapp/src/App.tsx` (Modify), `webapp/src/module/home/pages/HomePage.test.tsx` (Create), `webapp/app/routes.test.tsx` (Create)
  - **Change:** `HomePage`: reads `{ user, logout }` from `useAuth`; renders "Signed in as `<username>`" and a `Button` "Log out" (`loading` showing "Logging out…"); on click `await logout()` then `navigate('/login', { replace: true })`. `auth.routes.tsx` exports `authRoutes: RouteObject[]` — a `GuestGuard` layout route with children `/login` (`LoginPage`) and `/register` (`RegisterPage`). `home.routes.tsx` exports `homeRoutes: RouteObject[]` — an `AuthGuard` layout route with child `/` (`HomePage`). `app/routes.tsx` exports `appRoutes: RouteObject[] = [...authRoutes, ...homeRoutes, { path: '*', element: <Navigate to="/" replace /> }]`. `App.tsx`: remove the scaffold content and its `./App.css` import; `const router = createBrowserRouter(appRoutes)`; render `<AuthProvider><RouterProvider router={router} /></AuthProvider>`. The scaffold's `App.css` and `src/assets/` stay in place, unused.
  - **Test:** `webapp/src/module/home/pages/HomePage.test.tsx` — text and logout navigation (AC-62). `webapp/app/routes.test.tsx` — `createMemoryRouter(appRoutes)` with a mocked `useAuth`: AC-63's three visits.
  - **Covers:** FR-13, AC-62, AC-63
  - **Depends on:** TASK-18, TASK-19, TASK-20
  - **Done when:** `cd webapp && npm test` exits `0`, `npm run typecheck` and `npm run lint` exit `0`.

- [x] **TASK-28 — Dev topology, web config (v1.1)**
  - **Files:** `webapp/.env.example` (Modify), `webapp/app/axios/http.test.ts` (Modify), `webapp/app/devTopology.test.ts` (Create)
  - **Change:** `webapp/.env.example` holds the single line `VITE_API_BASE_URL=http://kliq.test` (remove `VITE_BACKEND_URL`; spec §14). `vite.config.ts` and `axiosInstance.ts` already match D-22: no change. Also closes the web half of verify v2 Finding #6 under spec v1.1.
  - **Test:** `http.test.ts` — AC-52 adds the development case: `vi.stubEnv('MODE', 'development')`, `vi.resetModules()`, re-import `./axiosInstance`, expect `defaults.baseURL` to be `''`; `vi.unstubAllEnvs()` afterwards. `devTopology.test.ts` (`// @vitest-environment node`) — call the default export of `vite.config.ts` with `{ mode: 'development', command: 'serve' }` and assert `server.port` `3010`, `server.strictPort` `true`, and `server.proxy` keys `/api` and `/sanctum`; read `.env.example` with `node:fs` and assert a non-empty `VITE_API_BASE_URL=` line and no `VITE_BACKEND_URL` (AC-73). If `tsc -b` rejects importing `vite.config.ts` from the app project, read the config's text with `node:fs` instead.
  - **Covers:** FR-10, AC-52, AC-73
  - **Depends on:** TASK-14
  - **Done when:** `cd webapp && npm test -- app/` passes and `npm run typecheck` exits `0`.

- [x] **TASK-29 — `AdminGuard` (v1.1)**
  - **Files:** `webapp/src/module/auth/guards/guards.test.tsx` (Modify)
  - **Change:** None to `AdminGuard.tsx`: built in commit `3029c86`, it matches FR-16. Complete its test.
  - **Test:** `guards.test.tsx` — the four AC-71 cases with `AdminGuard` as a layout route: `loading` → "Loading…" with role `status`; `unauthenticated` → `/login` with `state.from.pathname` equal to the guarded path; authenticated with `is_admin` `false` → `/`; with `is_admin` `true` → the child renders.
  - **Covers:** FR-16, AC-71, EC-20
  - **Depends on:** TASK-18
  - **Done when:** `cd webapp && npm test -- src/module/auth/guards` passes.

- [x] **TASK-30 — Home app shell per FR-17 (v1.1)**
  - **Files:** `webapp/src/module/home/pages/HomePage.tsx` (Modify), `webapp/src/module/home/pages/HomePage.test.tsx` (Modify)
  - **Change:** `isPlaying` starts `false` (`useState(false)`, line 35), so the 1-second interval runs only after play (NFR-11). In the admin dialog, replace the "Backend API Target: `http://kliq.test`" and "PostgreSQL port 5432 • Sanctum cookie authentication" lines with one static line that names no host, URL, port or database (for example "Admin tools arrive with the admin dashboard."); keep the "Done" control. No other change: the light / dark pass is verify v2 Finding #9 (`/webkit-fix`).
  - **Test:** `HomePage.test.tsx` — AC-62 (badge absent when `is_admin` is `false`, present with text "Admin" when `true`; Log out → `/login`); AC-69 (`http` mocked: no call; the five nav clicks show their headings; with Parties open and fake timers, `04:18` is unchanged after 3 s); AC-70 (admin: dialog heading "Kliq Administrator Control Center", no `kliq.test`, `localhost`, `http`, `5432`, `PostgreSQL`; non-admin: no `role="dialog"`).
  - **Covers:** FR-17, NFR-11, AC-62, AC-69, AC-70
  - **Depends on:** TASK-21
  - **Done when:** `cd webapp && npm test -- src/module/home` passes and `grep -nE "kliq\.test|5432|PostgreSQL" webapp/src/module/home/pages/HomePage.tsx` prints nothing.

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised (§8) and the project's checks pass. The per-task tests already exist (each task's Test line); this phase adds the cross-task tests and runs everything together.
- **Exit check:** `cd backend && php artisan test` and `cd webapp && npm test && npm run typecheck && npm run lint` exit `0`; §8 walked; MT-01 to MT-07 each recorded as pass or `not run — <reason>`.

- [x] **TASK-22 — Cross-task backend tests**
  - **Files:** `backend/tests/Feature/Api/RouteMapTest.php` (Create), `backend/tests/Feature/Auth/AuthFlowTest.php` (Create)
  - **Change:** `RouteMapTest` (extends `Tests\TestCase`, no database): reads `app('router')->getRoutes()` and asserts the four route names, URIs, methods and middleware of AC-04; `GET /api/auth/user` and `GET /api/user` return `404` `NOT_FOUND` (AC-05). `AuthFlowTest` (disposable database): token flow — register, login with `device_name`, `GET /api/v1/auth/user`, logout, user again `401`; session flow with `Origin` — register, replay the register response's cookies on `GET /api/v1/auth/user` (`401`, AC-22), login, replay the login cookie on user, logout, replay `401`.
  - **Covers:** AC-04, AC-05, AC-22, AC-27, AC-36, AC-37
  - **Depends on:** TASK-13
  - **Done when:** `cd backend && php artisan test --filter "RouteMapTest|AuthFlowTest"` passes.

- [x] **TASK-23 — Full run and manual walk**
  - **Files:** None — manual
  - **Change:** Run `cd backend && php artisan test` (whole suite), `./vendor/bin/pint --test` when present, `php artisan route:list --path=api/v1`, the AC-64 commands (`test ! -d backend/app/Domain`, `test ! -d backend/app/Http/Resources`, `grep -rl JsonResource backend/app`), and the AC-51 `grep` loop of TASK-07. Run `cd webapp && npm test && npm run typecheck && npm run lint && npm run build`. With the servers of §9 command 9 running, walk MT-01 to MT-07 from spec §12; a scenario that needs a browser the implementing session does not have is recorded as `not run — needs a browser`.
  - **Covers:** SC-01 to SC-06, AC-51, AC-64, AC-65, AC-66
  - **Depends on:** TASK-21, TASK-22
  - **Done when:** every command above exits `0`, `grep -rl JsonResource backend/app` prints nothing, and each of MT-01 to MT-07 is recorded.

- [x] **TASK-31 — Full run and manual walk (v1.1)**
  - **Files:** None — manual
  - **Change:** Run `cd backend && php artisan test` (whole suite) and `./vendor/bin/pint --test` when present; `cd webapp && npm test && npm run typecheck && npm run lint` (no `npm run build`: no v1.1 task changes the bundle config); the AC-68 `grep`; the AC-64 commands. With §9 command 9 running, walk MT-01, MT-07 and MT-08 from spec §12; a scenario that needs a browser the session does not have is recorded as `not run — needs a browser`.
  - **Covers:** SC-01, AC-64, AC-65, AC-66, AC-68, AC-74
  - **Depends on:** TASK-24 to TASK-30, and verify v2 Findings #1 to #5 and #9 fixed by `/webkit-fix` (the AC-68 `grep` also covers `LoginPage.tsx`)
  - **Done when:** every command exits `0`, the AC-68 `grep` prints nothing, and MT-01, MT-07 and MT-08 are each recorded.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | `cd backend && php artisan test --filter UsersSchemaTest` | TASK-04 |
| AC-02 | Automated | `cd backend && php artisan test --filter UsersSchemaTest` | TASK-04, TASK-24 (`role` index) |
| AC-03 | Automated | `cd backend && php artisan test --filter UserModelTest` | TASK-05, TASK-24 (v1.1 fillable, role constants) |
| AC-04 | Automated | `cd backend && php artisan test --filter RouteMapTest` | TASK-22 |
| AC-05 | Automated | `cd backend && php artisan test --filter RouteMapTest` | TASK-22 |
| AC-06 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` and `--filter ApiResponseTest` | TASK-10 |
| AC-07 | Automated | `cd backend && php artisan test --filter ApiEnvelopeTest` | TASK-06 |
| AC-08 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` | TASK-12 |
| AC-09 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` | TASK-10 |
| AC-10 | Automated | `cd backend && php artisan test --filter CurrentUserEndpointTest` | TASK-11 |
| AC-11 | Automated | `cd backend && php artisan test --filter ApiEnvelopeTest` | TASK-06 |
| AC-12 | Automated | `cd backend && php artisan test --filter ApiEnvelopeTest` | TASK-06 |
| AC-13 | Automated | `cd backend && php artisan test --filter ApiEnvelopeTest` | TASK-06 |
| AC-14 | Automated | `cd backend && php artisan test --filter ApiEnvelopeTest` and `--filter ApiResponseTest` | TASK-06 |
| AC-15 | Automated | `cd backend && php artisan test --filter ApiEnvelopeTest` | TASK-06 |
| AC-16 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` | TASK-10 |
| AC-17 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` | TASK-10 |
| AC-18 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` | TASK-10 |
| AC-19 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` | TASK-10 |
| AC-20 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` | TASK-10 |
| AC-21 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` | TASK-10 |
| AC-22 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` (no `token` key) and `--filter AuthFlowTest` (cookie replay `401`) | TASK-10 |
| AC-23 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` | TASK-10, TASK-24 (`role` in the body) |
| AC-24 | Automated | `cd backend && php artisan test --filter RegisterHandlerTest` | TASK-10 |
| AC-25 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` | TASK-10 |
| AC-26 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` (cookie flags also MT-02; the v1.1 eight keys are already asserted at `LoginEndpointTest.php:54`) | TASK-12 |
| AC-27 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` and `--filter AuthFlowTest` (also MT-05) | TASK-12 |
| AC-28 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` | TASK-12 |
| AC-29 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` (also MT-06) | TASK-12 |
| AC-30 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` | TASK-12 |
| AC-31 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` | TASK-12 |
| AC-32 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` | TASK-12 |
| AC-33 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` | TASK-12 |
| AC-34 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` | TASK-12 |
| AC-35 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` | TASK-12 |
| AC-36 | Automated | `cd backend && php artisan test --filter LogoutEndpointTest` and `--filter AuthFlowTest` (also MT-05) | TASK-13 |
| AC-37 | Automated | `cd backend && php artisan test --filter LogoutEndpointTest` and `--filter AuthFlowTest` | TASK-13 |
| AC-38 | Automated | `cd backend && php artisan test --filter LogoutEndpointTest` | TASK-13 |
| AC-39 | Automated | `cd backend && php artisan test --filter LogoutEndpointTest` | TASK-13 |
| AC-40 | Automated | `cd backend && php artisan test --filter CurrentUserEndpointTest` | TASK-11, TASK-24 (eight keys) |
| AC-41 | Automated | `cd backend && php artisan test --filter GetCurrentUserQueryTest` | TASK-11, TASK-24 (`admin` case) |
| AC-42 | Automated | `cd backend && php artisan test --filter AccountActiveMiddlewareTest` (also MT-06) | TASK-08 |
| AC-43 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` (also MT-04) | TASK-12 |
| AC-44 | Automated | `cd backend && php artisan test --filter LoginEndpointTest` | TASK-12 |
| AC-45 | Automated | `cd backend && php artisan test --filter RegisterEndpointTest` | TASK-10 |
| AC-46 | Automated | `cd backend && php artisan test --filter AuthRateLimitersTest` | TASK-09 |
| AC-47 | Automated | `cd backend && php artisan test --filter CorsTest` | TASK-07 |
| AC-48 | Automated | `cd backend && php artisan test --filter CorsTest` | TASK-07 |
| AC-49 | Automated | `cd backend && php artisan test --filter CorsTest` (also MT-02) | TASK-07 |
| AC-50 | Automated | `cd backend && php artisan test --filter CorsTest` | TASK-07 |
| AC-51 | Manual | The `grep` loop in TASK-07 and TASK-23 prints nothing | TASK-07 |
| AC-52 | Automated | `cd webapp && npm test -- app/axios/http.test.ts` | TASK-14, TASK-28 (development case) |
| AC-53 | Automated | `cd webapp && npm test -- app/axios/http.test.ts` | TASK-14 |
| AC-54 | Automated | `cd webapp && npm test -- app/axios/axiosApiErrors.test.ts` | TASK-14 |
| AC-55 | Automated | `cd webapp && npm test -- app/axios/axiosApiErrors.test.ts` | TASK-14 |
| AC-56 | Automated | `cd webapp && npm test -- src/components/ui` | TASK-15 |
| AC-57 | Automated | `cd webapp && npm test -- src/module/auth/api` | TASK-16 |
| AC-58 | Automated | `cd webapp && npm test -- src/module/auth/context` | TASK-17 |
| AC-59 | Automated | `cd webapp && npm test -- src/module/auth/guards` | TASK-18 |
| AC-60 | Automated | `cd webapp && npm test -- src/module/auth/pages/LoginPage` (also MT-01, MT-04) | TASK-19 |
| AC-61 | Automated | `cd webapp && npm test -- src/module/auth/pages/RegisterPage` (also MT-03) | TASK-20 |
| AC-62 | Automated | `cd webapp && npm test -- src/module/home` | TASK-21, TASK-30 (badge) |
| AC-63 | Automated | `cd webapp && npm test -- app/routes.test.tsx` | TASK-21 |
| AC-64 | Manual | `test ! -d backend/app/Domain && test ! -d backend/app/Http/Resources && ! grep -rl JsonResource backend/app` | TASK-23 |
| AC-65 | Automated | `cd backend && php artisan test` and `cd webapp && npm test` | TASK-03 |
| AC-66 | Manual | MT-07 | TASK-23, TASK-31 |
| AC-67 | Automated | `cd backend && php artisan test --filter AdminAccessTest` | TASK-26 |
| AC-68 | Automated + Manual | `cd backend && php artisan test --filter DatabaseSeederTest`; `grep -rniE "softdev\|admin123" backend/app backend/database backend/routes webapp/src webapp/app` prints nothing | TASK-25, TASK-31 |
| AC-69 | Automated | `cd webapp && npm test -- src/module/home` | TASK-30 |
| AC-70 | Automated | `cd webapp && npm test -- src/module/home` | TASK-30 |
| AC-71 | Automated | `cd webapp && npm test -- src/module/auth/guards` | TASK-29 |
| AC-72 | Automated | `cd backend && php artisan test --filter DevTopologyTest` | TASK-27 |
| AC-73 | Automated | `cd webapp && npm test -- app/devTopology.test.ts` | TASK-28 |
| AC-74 | Manual | MT-08 | TASK-31 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `git init` in `/Users/macbookpro/Desktop/app/herd/kliq` (this folder is not a git repository; spec A-03) | Before `/webkit-implement` (the Branch Gate creates branch `T00001`) | Delete `.git` only while it holds no commit |
| 2 | `composer create-project laravel/laravel backend` | Before TASK-01 | `rm -rf backend` before any task has run |
| 3 | `cd backend && php artisan install:api` (installs Sanctum, creates `routes/api.php` and the `personal_access_tokens` migration; answer no to a migrate prompt) | Before TASK-01 | Repeat command 2 in an empty folder |
| 4 | `createdb kliq && createdb kliq_test`, then set `DB_CONNECTION=pgsql`, `DB_HOST`, `DB_PORT`, `DB_USERNAME`, `DB_PASSWORD` in `backend/.env` (tests need `kliq_test`; Docker is the alternative, see §1 Tests) | Before TASK-01 | `dropdb kliq_test && dropdb kliq` |
| 5 | `cd backend && php artisan config:publish cors` (skip if `config/cors.php` exists); if `config/sanctum.php` is missing after command 3, `php artisan vendor:publish --provider="Laravel\Sanctum\SanctumServiceProvider"` | Before TASK-07 | Delete the published config files |
| 6 | `npm create vite@latest webapp -- --template react-ts`, then `cd webapp && npm install && npm install react-router-dom axios tailwindcss @tailwindcss/vite` | Before TASK-02 | `rm -rf webapp` before any task has run |
| 7 | `cp webapp/.env.example webapp/.env`, and merge the new keys of `backend/.env.example` into `backend/.env` | After TASK-02 (web) and after TASK-07 (backend) | Restore the previous `.env` files |
| 8 | `cd backend && php artisan migrate` (the dev database `kliq`) | After TASK-04 | `php artisan migrate:rollback` |
| 9 | Serve the API (Herd at `http://kliq.test`, or `cd backend && php artisan serve`) and, in another terminal, `cd webapp && npm run dev` (`:3010`; MT-01 to MT-08) | After TASK-21 | Stop both processes |
| 10 | Optional: add a `kliq` row to `.agents/rules/core/project-gate.md` and create `.agents/config/kliq.yml`. This ticket changes neither; without them the version step runs in `recommend` mode | Any time before the version step of `/webkit-implement` | Delete the row and the file |
| 11 | Merge the v1.1 values into the local `.env` files: `backend/.env` gets `APP_URL`, `FRONTEND_URL`, `SANCTUM_STATEFUL_DOMAINS`, `CORS_ALLOWED_ORIGINS` from `backend/.env.example`; `webapp/.env` gets `VITE_API_BASE_URL` | After TASK-27 and TASK-28 | Restore the previous `.env` files |
| 12 | On every database where `db:seed` ran, retire the demo admin, whose password `admin123` was published: `cd backend && php artisan tinker --execute="App\Models\User::withTrashed()->where('email', 'softdev@gmail.com')->forceDelete();"`, or set a new password instead of deleting it | Now, and before any shared deployment | None for the delete; promote a real account with `forceFill(['role' => 'admin'])` when one is needed (D-21) |

---

## 10. Plan Change Log

> - **Spec Minor change** that affects the plan: edit the affected tasks in place, bump **Plan Revision**, add a row. **Based on Spec Version** is unchanged.
> - **Spec Major change**: bring the plan to the new version, set **Based on Spec Version** to it, bump **Plan Revision**, add a row.
> - **Plan-only correction** (wrong path, missing task, wrong order; the spec is right): edit in place, bump **Plan Revision**, add a row.
> - A task already ticked `[x]` is never edited or unticked. A change to finished work is a new task appended to its phase.

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-26 | 1.0 | Created plan | All |
| 2 | 2026-10-26 | 1.0 | Case 1 verification alignment for users.role and EnsureUserIsAdmin | None (Tasks 04, 05, 08 already fulfilled) |
| 3 | 2026-10-28 | 1.1 | Spec v1.1 (Major): appended tasks for the role contract, no seeded account, no Gate, the `:3010` dev topology (backend and web), `AdminGuard` and the Home app shell, plus a v1.1 full run; Reuse Map, File Change Map (rows 84–102), Acceptance Walk (AC-67 to AC-74) and §9 commands 9, 11, 12 updated. Ticked tasks unchanged | TASK-24 to TASK-31 (new) |
