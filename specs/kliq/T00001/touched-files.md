# Touched Files — Account Registration & Login (token auth) + the /api/v1 base

| Field | Value |
| --- | --- |
| Ticket | T00001 (kliq) |
| Context Run | v1 — 2026-10-26 |

## 1. Modify

None. No Kliq code exists (`find /Users/macbookpro/Desktop/app/projects -maxdepth 7 -iname '*kliq*'` finds only `.agents/workspace/guides/kliq` and `.agents/specs/kliq`).

## 2. Create (candidate)

The repo location and layout are unconfirmed (context.md §6 Q1): paths follow the QueueMic-style `backend/` + `webapp/` layout and the kit's Laravel and React structure. Backend names are candidates; the validation and FormRequest choices depend on context.md §6 Q2.

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `backend/routes/api.php`, `backend/routes/api/auth.php` | Route orchestrator with a `v1` prefix, public register and login, `auth:sanctum` logout and current user | `grep -c -i kliq graphify-out/graph.json` → 0; no Kliq code |
| `backend/app/Http/Controllers/Auth/AuthController.php` | Thin controller calling the Handlers and the Query | same search → no match |
| `backend/app/Http/Requests/Auth/RegisterRequest.php`, `LoginRequest.php` | Input validation for the two public endpoints | same search → no match |
| `backend/app/Handlers/Auth/` (register, login, logout) and `backend/app/Queries/Auth/GetCurrentUserQuery.php` | Write and read steps in the kit's static `execute()` shape | same search → no match |
| `backend/app/Models/User.php` and `backend/database/migrations/<timestamp>_create_users_table.php` | `users` table with unique `username` and `email` and soft deletion, per the canonical DB spec | same search → no match |
| `backend/config/sanctum.php`, `backend/config/cors.php`, an auth rate limiter in `backend/app/Providers/AppServiceProvider.php` | Sanctum, environment-specific CORS, strict throttling on login and registration | same search → no match |
| `webapp/` (Vite + React + TypeScript scaffold) and `webapp/app/axios/http.ts` | Web client shell and the HTTP wrapper with 401 handling | `find … -iname '*kliq*'` → no webapp |
| `webapp/src/module/auth/` (`api/auth.api.ts`, `pages/LoginPage.tsx`, `pages/RegisterPage.tsx`, `context/AuthContext.tsx`, `guards/`, `route/auth.routes.tsx`) | Login and register screens, auth state, route guards | same search → no match |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `.agents/workspace/guides/kliq/Functional Requirements/3.1 Authentication and Account Management.md:5-121` | Register, login, logout, auth state and security requirements | The slice's behavior source |
| `.agents/workspace/guides/kliq/System Architecture/4.7 Authentication Architecture.md:1-40` | Login flow and Sanctum candidate | The flow the chain follows |
| `.agents/workspace/guides/kliq/API Specification/API SPECIFICATION.md:75-243` | Base URL, versioning, auth flow, auth endpoints | Endpoint and request shapes |
| `.agents/workspace/guides/kliq/API Specification/API SPECIFICATION.md:1307-1383` | Response format, error format, status codes | The base every later ticket inherits |
| `.agents/workspace/guides/kliq/Security Architecture and Threat Model/SECURITY ARCHITECTURE AND THREAT MODEL.md:155-293` | Auth architecture, password, account status, session and device rules | Security rules for login and logout |
| `.agents/workspace/guides/kliq/Database Design and ERD Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md:169-188` and `.agents/workspace/guides/kliq/Database Design and Entity-Relationship Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md:173-192` | The `users` table in each spec | Compare before choosing the canonical one |
| `.agents/rules/conditional/backend.md:57-72`, `:96-104` | Controller and response shape, (React) auth, routes, throttle | Nearest kit model for a Laravel API with Sanctum |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `.agents/workspace/guides/kliq/**` | The SRS is the source of truth and read-only; contradictions go to the spec as questions |
| `app/`, `resources/`, `routes/`, `database/` of this SubHRMS repo | A different product with the opposite database conventions |
| `.agents/rules/**`, `.agents/config/**`, `.agents/resources/templates/**` | Kit files; adding a `kliq` row or a `kliq.yml` is the user's decision (context.md §6 Q2) |
| `.agents/specs/kliq/T00002/` to `T00005/` | Owned by the sibling tickets |
| `backend/app/Models/Profile.php` and the profile endpoints | Owned by T00002 |
| `/api/v1/auth/forgot-password`, `reset-password`, `email/verify` (`API:245-265`) | Left for a later ticket; not part of this slice |
| `mobapp/` and any desktop (Tauri) client | Deferred: web first (`Introduction/1.5 Scope and Limitations.md:55`) |
| `vendor/`, `node_modules/` | Generated or vendored code |

## 5. Tests

None exist: there is no Kliq code. New tests belong as follows.

| Path | Status | Covers |
| --- | --- | --- |
| `backend/tests/Feature/Auth/AuthEndpointsTest.php` | new | Register, login, logout, current user: validation, 401, 429, status and response keys (`conditional/testing.md:21-23`) |
| `backend/tests/Feature/Auth/UsersSchemaTest.php` | new | `users` columns and unique indexes after migration (`conditional/testing.md:23`) |
| `webapp/src/module/auth/**/*.test.tsx` | new, runner missing | Login and register pages, `auth.api.ts` with the HTTP client mocked (`conditional/testing.md:39-41`, file location `:43`); Vitest + React Testing Library per `Testing and Quality Assurance/TESTING AND QUALITY ASSURANCE.md:1787-1788`; the implementing skill sets the runner up (`conditional/testing.md:45`) |
