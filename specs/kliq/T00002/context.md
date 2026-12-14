# Ticket Context — User Profile Basics

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00002 (kliq) |
| Feature | User Profile Basics |
| Request | /webkit-context T00001–T00005 for the Kliq docs in .agents/workspace/guides/kliq (user planning to build Kliq through specs; first 5 tickets as small slices so T00006+ can be added) — slice: User profile basics |
| Context Run | v1 — 2026-10-26 — initial |
| Graphify | absent — graphify-out/graph.json indexes SubHRMS only (0 "kliq" matches), no Kliq code exists · commands: none |

---

## 1. Purpose (as requested)

A signed-in Kliq user can see and edit their own profile (display name, username, avatar, bio, custom status), and can open another user's public profile; the profile row is created automatically when an account is registered (FR 3.2). This is the second thin slice of Kliq, after account registration and login (T00001). Left for later tickets: privacy and visibility controls, presence states, settings and preferences, user search, mutual communities, the file-storage pipeline, account and credential changes.

## 2. Project Facts That Matter

- Evidence paths below are relative to `.agents/workspace/guides/kliq/` (the Kliq SRS); no Kliq code exists yet (`grep -ril kliq graphify-out/graph.json` → 0; no `*kliq*` outside `.agents/docs`).
- Project `kliq` has no row in `core/project-gate.md`, no `.agents/config/kliq.yml`, no blueprint: which kit conventions bind it is T00001's Open Question (T00001 context §6).
- Stack: Laravel, Sanctum, PostgreSQL, React + TypeScript + Vite — `System Architecture/4.32 Recommended Initial Technology Stack.md:5-25`; web-first — `Introduction/1.5 Scope and Limitations.md:55`.
- Account and profile are separate: `users` holds authentication data, `profiles` the presentation data, 1:1 — `Database Design and ERD Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md:226-238` (spec A), `Database Design and Entity-Relationship Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md:250-256` (spec B).
- Foreign keys and soft deletion are the DB convention (`profiles.user_id` → `users.id`) — spec B `:1298-1307`, spec A `:114-126`.
- API envelope is `{success, message, data}` with a separate error shape — `API Specification/API SPECIFICATION.md:1311-1319,1338-1356`; it differs from the kit's `['message' => …]` error rule (T00001 decision).

## 3. Key Findings

- **Entry point:** `PATCH /api/v1/profile` updates the own profile; the example body carries only `display_name` and `bio` — `API Specification/API SPECIFICATION.md:283-296`.
- **Entry point:** `GET /api/v1/users/{user}` returns an authorized user's public profile; the sample response is `id, username, display_name, avatar_url, status` — `API Specification/API SPECIFICATION.md:273-279,1771-1781`.
- **Entry point:** `POST /api/v1/profile/avatar` (multipart) — `API Specification/API SPECIFICATION.md:300-306`; type/size validation and replace/remove — `Functional Requirements/3.2 User Profile Management.md:38-49`.
- The profile is auto-created after registration (`Functional Requirements/3.2 User Profile Management.md:7`); registration is `POST /api/v1/auth/register`, owned by T00001 — `API Specification/API SPECIFICATION.md:173`.
- `profiles` columns (`user_id, display_name, bio, avatar_file_id, status_message`) are identical in both DB specs — spec A `:213-224`, spec B `:237-248`; `username` lives on `users`, unique — spec A `:179,195`, `Functional Requirements/3.27 Business Rules and System Constraints.md:24`.
- `avatar_file_id` points at the `files` table (metadata only; binary in object storage) — spec A `:883-917`; the upload pipeline is not this slice (boundary: store/serve belongs to a later file ticket).
- Profile business rules: owner-only edits, visibility follows privacy settings, image restrictions, username change frequency "configured" — `Functional Requirements/3.27 Business Rules and System Constraints.md:36-42`.
- FR 3.1.6 also lists "update display name / profile image" under account management — `Functional Requirements/3.1 Authentication and Account Management.md:71,74`; the profile fields are owned here, account/credential changes stay with T00001. Downstream: messages reference the user, not a copy of the profile — spec A `:77` (T00003).

## 4. Rules That Apply

- `conditional/backend.md` and `conditional/database.md` — controller, Query/Handler, migration and model for `profiles`
- `conditional/testing.md` §Every Code Change Ships With a Test (`:11`) — feature, schema and unit tests
- `conditional/system-awareness.md` — scan before creating any file, table or route
- `conditional/frontend.md` + `conditional/frontend-react.md` — profile pages (applicability to Kliq is T00001's question); `conditional/ui-design.md` for the screens
- `core/security-baseline.md` — validate input, owner-only writes, escape output, upload checks; `core/project-gate.md` §3

## 5. Risks

- The two DB specs differ where this slice reaches: `files` columns (A `uploaded_by, storage_provider, visibility` `:891-898` vs B `owner_id, storage_disk, extension` `:629-634`) and `users` (A `last_login_at` `:200` vs B `last_seen_at` `:204`); `profiles` itself matches — a wrong pick forks the avatar and last-seen columns.
- "status" is ambiguous: `profiles.status_message` (spec A `:221`, spec B `:245`) vs `"status": "online"` in the API sample (`API Specification/API SPECIFICATION.md:1779`) vs presence states (`Functional Requirements/3.2 User Profile Management.md:73-76`); merging them couples this slice to presence.
- SRS says use Laravel API Resources (`API Specification/API SPECIFICATION.md:1761-1783`; `System Architecture/4.6 Domain Modules.md:42-45`) but the kit bans them (`core/project-gate.md` §3): the public-profile shape (no email/password, `:1763-1769`) must be built in the Query output.
- Profile viewing must follow privacy settings (`Functional Requirements/3.2 User Profile Management.md:65`; 3.27:37) but privacy settings are a later ticket, and the FR 3.2 privacy list is cut off mid-sentence (`:89`): an unrestricted public profile could over-expose fields.
- User-generated profile fields are an XSS vector (`Security Architecture and Threat Model/SECURITY ARCHITECTURE AND THREAT MODEL.md:1526-1528`) and profile updates need CSRF cover if cookie-based Sanctum is chosen (`:691-697`).

## 6. Open Questions

- Where does the Kliq code repo live and how is it scaffolded (candidate paths `backend/` + `webapp/`, unconfirmed)? Kit conventions, canonical DB spec and the SRS-vs-kit conflicts are decided in T00001.
- Who creates the `profiles` row at registration (`Functional Requirements/3.2 User Profile Management.md:7`): T00001's register Handler (needing this ticket's `profiles` migration first) or a hook in this ticket? It fixes the migration order of T00001 and T00002.
- Which fields does `PATCH /api/v1/profile` accept: the API example shows `display_name` and `bio` only (`API Specification/API SPECIFICATION.md:289-296`) while FR lists username and status too (`Functional Requirements/3.2 User Profile Management.md:27-32`)? Is username editable at all, and with what change frequency (`:28`; 3.27:39)? It lives on T00001's `users` table.
- What is `{user}` in `GET /api/v1/users/{user}` — id, username or a public id (`API Specification/API SPECIFICATION.md:276`; sample id 25 `:1775`; spec B suggests public ids `:167-169`)? Which fields may a viewer see before privacy settings exist?
- Does this slice ship avatar upload (a minimal `files` table and storage) or keep `avatar_file_id` nullable and defer upload to the file ticket? The size and type limits are only "configured" (`Functional Requirements/3.2 User Profile Management.md:42-43`; 3.27:38).
- Is the own profile read through `GET /api/v1/auth/user` (account info, `API Specification/API SPECIFICATION.md:235-241`) or does it need a `GET /api/v1/profile` the SRS does not list? And which domain folder: 4.6 names no Profile domain (`System Architecture/4.6 Domain Modules.md:7-20`) — a new `Profile` domain or under Auth/Settings?

<!-- Run history -->
