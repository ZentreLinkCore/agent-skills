# Ticket Context — Account Registration & Login (token auth) + the /api/v1 base

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00001 (kliq) |
| Feature | Account registration & login (token auth) + the /api/v1 base |
| Request | /webkit-context T00001–T00005 for the Kliq docs in .agents/workspace/guides/kliq (user planning to build Kliq through specs; first 5 tickets as small slices so T00006+ can be added) — slice: account registration & login (token auth) + the /api/v1 base |
| Context Run | v1 — 2026-10-26 — initial |
| Graphify | absent — graphify-out/graph.json indexes SubHRMS only (0 "kliq" matches), no Kliq code exists · commands: none |

---

## 1. Purpose (as requested)

The user plans to build Kliq (real-time chat, topic channels, synchronized media sharing) through specs, in small slices. This first slice lets a visitor register an account, log in, log out and be recognised as the current user over a versioned REST API (`/api/v1/auth/*`) on Laravel Sanctum, and fixes the base every later ticket inherits: the `/api/v1` prefix, the response and error shape, the status codes and rate limiting of the auth endpoints. Left for later tickets: password change/reset, email verification, profile fields, settings, device/session list, account-status administration, 2FA/OAuth, roles and permissions.

## 2. Project Facts That Matter

- Evidence paths are relative to `.agents/workspace/guides/kliq/` (the Kliq SRS); **no Kliq code exists** (`find /Users/macbookpro/Desktop/app/projects -maxdepth 7 -iname '*kliq*'` finds only `.agents/workspace/guides/kliq` and `.agents/specs/kliq`; 0 matches in the graph). Aliases: `API` = `API Specification/API SPECIFICATION.md`; `SEC` = `Security Architecture and Threat Model/SECURITY ARCHITECTURE AND THREAT MODEL.md`; `DB-A` = `Database Design and ERD Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md` (ch. 5); `DB-B` = `Database Design and Entity-Relationship Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md` (ch. 9); `FR-3.1` = `Functional Requirements/3.1 Authentication and Account Management.md`; `FR-3.2` = `Functional Requirements/3.2 User Profile Management.md`; `FR-3.14` = `Functional Requirements/3.14 API and Cross-Platform Access.md`; `ARCH-4.4`, `ARCH-4.7` = `System Architecture/4.4 Backend API Layer.md`, `…/4.7 Authentication Architecture.md`.
- Stack: Laravel + Sanctum + PostgreSQL + Redis; React + TypeScript + Vite web client — `System Architecture/4.32 Recommended Initial Technology Stack.md:7-13`. Web first; mobile and desktop come later but auth must serve all three — `Introduction/1.5 Scope and Limitations.md:5,55`, `FR-3.1:123-133`.
- Endpoints are URL-versioned, `/api/v1/<resource>` — `ARCH-4.4:23-38`, `API:97-107`.
- Kit gaps for Kliq (verified): no `kliq` row in `.agents/rules/core/project-gate.md:7-11`, no `.agents/config/kliq.yml` (only `queuemic.yml`), no `.agents/workspace/blueprints/kliq/` (`grep -ril kliq` over rules, config, skills, template, blueprint, `AGENTS.md` → none).
- The `users` and `profiles` tables use FK constraints and soft deletion (`deleted_at`) in both DB specs — `DB-A:169-188`, `DB-B:173-192`; the kit's (React) database rule points the same way (`.agents/rules/conditional/database.md:29-31`), the opposite of SubHRMS.

## 3. Key Findings

- **Entry point:** `POST /api/v1/auth/register` (`username`, `email`, `password`, `password_confirmation`), `POST /api/v1/auth/login` (`email`, `password`), `POST /api/v1/auth/logout` (auth required), `GET /api/v1/auth/user` — `API:170-243`.
- Response contracts are thin: register returns `user.id` and `username` only, with no token (`API:191-204`); login has a request example and no response example (`API:208-221`), so what login returns is not stated.
- Mechanism is "Laravel Sanctum as the initial candidate" (`ARCH-4.7:28`, `API:134`, `FR-3.14:92`); the web client may use cookies with CSRF (`SEC:693`, `SEC:257-260`) while mobile and desktop "may differ" (`API:158-164`); FR 3.1.2 says "session or access token" (`FR-3.1:26`).
- Login must check account status before granting access (`SEC:175-190`, `SEC:247`); the state names differ per doc: Active/Suspended/Disabled/Pending Verification (`FR-3.1:84-89`), Active/Inactive/Pending Verification/Suspended/Deleted (`SEC:224-230`, `DB-B:217-223`); `DB-A:198` gives no values.
- Registration "creates the user's initial account and profile information" (`FR-3.1:15`) and a profile is created automatically (`FR-3.2:7`); `profiles` is 1:1 with `users` (`DB-A:209-238`, `DB-B:231-256`): the profile side belongs to T00002.
- `users` columns differ between the specs: `last_login_at` (`DB-A:184`) vs `last_seen_at` (`DB-B:188`); a session table appears as `user_sessions` in the DB-A entity list only (`DB-A:139`) and as `sessions` in DB-B (`DB-B:288-310`).
- Security controls for this slice: no plaintext, logging or API exposure of passwords (`SEC:196-214`); strict rate limit on login and registration (`API:1485-1499`, `SEC:731-748`); brute-force protection that must not enable lockout abuse (`SEC:1041-1053`); no account enumeration (`SEC:1031-1037`); environment-specific CORS, local origin `http://localhost:5173` (`SEC:708-727`).
- Base shared by later tickets: status codes (`API:1362-1383`), server-side validation (`API:1387-1405`), 401 for unauthenticated protected routes (`FR-3.14:102`), response and error envelope (`API:1307-1356`).

## 4. Rules That Apply

- `conditional/backend.md` §1–§2 (Query/Handler/Action, thin controllers, no API Resources) and §4 (React: Sanctum, FormRequests, routes by domain, `throttle`) as the nearest model, if it binds Kliq (Q2)
- `conditional/database.md` §1, §3 (React): real FKs, `deleted_at`
- `conditional/frontend.md` + `conditional/frontend-react.md` §2–§3: module layout, `http` wrapper, 401 handling, `AuthContext`/guards for the login and register pages
- `conditional/ui-design.md`: the two auth screens
- `conditional/testing.md` "Every Code Change Ships With a Test": PHPUnit Feature and schema tests; the React runner is set up by the implementing skill
- `conditional/system-awareness.md`: scan before creating
- `core/security-baseline.md`: validate input, rate-limit auth-adjacent routes (`:9`), no tokens in `localStorage` (`:11`)
- `core/project-gate.md` §3: Query/Handler/Action, no `app/Domain/`, no API Resources (`:33-35`)

## 5. Risks

- Three envelope shapes disagree: `success`/`message`/`data`/`error_code`/`request_id` (`API:1307-1356`), plain `data` and `{message, errors}` (`FR-3.14:158-203`), and the kit's `['message' => …]` error (`.agents/rules/conditional/backend.md:60`); every later ticket copies whichever this one picks.
- Implementing the SRS verbatim breaks kit rules: `app/Domain/` and `Http/Resources/` (`System Architecture/4.6 Domain Modules.md:24-52`), "Laravel API Resources" (`API:1761`), versus `project-gate.md:34-35`.
- Two DB specs differ on `users` and sessions (`DB-A:184,139` vs `DB-B:188,288-310`); migrations written from the non-canonical one are rework.
- Cookie vs bearer is undecided and affects every client: web cookies need CSRF and stateful-domain setup (`SEC:691-704`); bearer tokens on web collide with the kit's no-tokens-in-`localStorage` rule (`security-baseline.md:11`); mobile and desktop need tokens (`API:158-164`).
- Account-status values are spelled three ways (see §3); the chosen set becomes DB values and API strings.

## 6. Open Questions

- Where does the Kliq code repo live and how is it scaffolded? Candidates in touched-files.md follow the QueueMic-style `backend/` + `webapp/` layout, unconfirmed.
- Which kit conventions bind Kliq (no `project-gate.md` row, no `kliq.yml`, no blueprint)? Is the (React) set (FormRequests, `src/components/ui/`, `http` wrapper) the intended one, and is a `.agents/config/kliq.yml` needed before `/webkit-implement`'s version step?
- Which DB spec is canonical: DB-A (chapter 5, 1514 lines) or DB-B (chapter 9, 2228 lines)? Also the primary-key type (`DB-A:1089-1103` leaves it open, `DB-B:146-169` says `BIGINT`, `API:199` shows `"id": 25`). T00002–T00005 point here.
- SRS vs kit, to decide in the spec: `app/Domain/` vs `app/{Queries,Handlers,Actions}/<Domain>/`; API Resources vs `response()->json`; which envelope and error shape (`API:1307-1356` vs the kit's); `/api/v1/…` vs the kit's unversioned `/api/<domain>` route groups (`backend.md:101`).
- Web auth mode: Sanctum stateful cookie with CSRF, or bearer token? What do register and login return (token, user, both), and does registration log the user in?
- Registration side effects: does it create the empty `profiles` row or does T00002 own that; which account-status value is initial, and does `pending_verification` block login in this slice?

<!-- Run history -->
