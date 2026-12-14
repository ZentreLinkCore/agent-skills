# Touched Files — User Profile Basics

| Field | Value |
| --- | --- |
| Ticket | T00002 (kliq) |
| Context Run | v1 — 2026-10-26 |

## 1. Modify

None. No Kliq code exists, so nothing is modified; the `users` model and migration belong to T00001 (see Do NOT Touch).

## 2. Create (candidate)

Repo location and layout are unconfirmed (context §6); paths follow the QueueMic-style `backend/` + `webapp/` layout and the kit's Query/Handler pattern, not SRS 4.6's `app/Domain/`.

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `backend/database/migrations/<timestamp>_create_profiles_table.php`, `backend/app/Models/Profile.php` | no `profiles` table or model | `grep -ril kliq graphify-out/graph.json` → 0; no `*kliq*` code path outside `.agents/docs` |
| `backend/routes/api/profile.php` (or lines in T00001's `backend/routes/api.php`) | routes `PATCH /api/v1/profile`, `GET /api/v1/users/{user}`, and `POST /api/v1/profile/avatar` if in scope | same → no `backend/` exists |
| `backend/app/Http/Controllers/Profile/ProfileController.php` | thin controller for the three routes | same → no match |
| `backend/app/Queries/Profile/GetPublicProfileQuery.php` | read of the public profile shape | same → no match |
| `backend/app/Handlers/Profile/UpdateProfileHandler.php` (plus an avatar Handler only if context §6 says upload is in scope) | write of profile fields | same → no match |
| `backend/app/Http/Requests/Profile/UpdateProfileRequest.php` | validation, if FormRequests are adopted (T00001 question) | same → no match |
| `webapp/src/module/profile/` (api module, `useProfile` hook, own-profile edit page, public-profile page) | web screens for the slice; layout depends on T00001's convention answer | `find` for `webapp/` → absent |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `.agents/workspace/guides/kliq/Functional Requirements/3.2 User Profile Management.md:5-65` | creation, management, image and viewing requirements | the slice's functional source |
| `.agents/workspace/guides/kliq/Functional Requirements/3.27 Business Rules and System Constraints.md:21-42` | account and profile rules (owner-only, unique username, image limits) | constraints the spec must carry |
| `.agents/workspace/guides/kliq/API Specification/API SPECIFICATION.md:271-318,1307-1405,1759-1783` | User API, response/error/validation format, public profile shaping | endpoint and envelope source |
| `.agents/workspace/guides/kliq/Database Design and ERD Specification/…:169-238` and `.agents/workspace/guides/kliq/Database Design and Entity-Relationship Specification/…:173-256` | `users` and `profiles` definitions in both DB specs | table source (specs differ elsewhere, see context §5) |
| `.agents/workspace/guides/kliq/Security Architecture and Threat Model/…:691-697,1526-1528` | CSRF and XSS requirements touching profile fields | security constraints |
| `.agents/rules/conditional/backend.md`, `database.md`, `testing.md:11` | kit patterns for Query/Handler, migrations and mandatory tests | applies once the Kliq repo exists |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `.agents/workspace/guides/kliq/**` | source of truth for the SRS; read-only for every ticket |
| `backend/app/Models/User.php`, the `users` migration, Sanctum config, auth middleware | owned by T00001; a needed `profile()` relation is a spec clarification, not an edit here |
| `backend/routes/api.php` beyond one loader or group line | route orchestrator created by T00001 |
| `files` table, storage disk config, upload pipeline | later file ticket; this slice only records the `avatar_file_id` boundary |
| `user_settings`, privacy preferences, presence and typing code | later settings/privacy and realtime tickets (T00004 owns the realtime mechanism) |
| `app/`, `resources/`, `routes/`, `database/` of this SubHRMS repo | different product |
| `.agents/rules/**` and `.agents/specs/kliq/T00001`, `T00003`, `T00004`, `T00005` | rules are read-only; the other tickets own their folders |
| mobile and desktop clients, `vendor/`, `node_modules/` | deferred (web-first, SRS 1.5.2) and vendored code |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `backend/tests/Feature/Profile/UpdateProfileTest.php` | new — no Kliq code exists | `PATCH /api/v1/profile`: validation, owner-only write, other users rejected |
| `backend/tests/Feature/Profile/PublicProfileTest.php` | new | `GET /api/v1/users/{user}`: only public fields returned, no email or password |
| `backend/tests/Feature/Profile/ProfilesSchemaTest.php` | new | `profiles` table, columns, `user_id` foreign key and uniqueness |
| `webapp/` component tests | new — no runner exists | profile edit and view components; SRS names Vitest + React Testing Library (`Testing and Quality Assurance/TESTING AND QUALITY ASSURANCE.md:1781-1789`) |

Placement follows `.agents/rules/conditional/testing.md:11` (`tests/Feature/<Domain>/<Subject>Test.php`, `<Table>SchemaTest.php`); the SRS names PHPUnit and Laravel HTTP tests for the backend (`:1781-1783`).
