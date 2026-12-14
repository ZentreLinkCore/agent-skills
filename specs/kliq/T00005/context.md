# Ticket Context — Community & Text Channel Basics

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (kliq) |
| Feature | Community & text channel basics |
| Request | /webkit-context T00001–T00005 for the Kliq docs in .agents/workspace/guides/kliq (user planning to build Kliq through specs; first 5 tickets as small slices so T00006+ can be added) — slice: create/list/join a community, create a text channel, post and list messages in it, owner vs member only |
| Context Run | v1 — 2026-10-26 — initial |
| Graphify | absent — graphify-out/graph.json indexes SubHRMS only (0 "kliq" matches), no Kliq code exists · commands: none |

---

## 1. Purpose (as requested)

The first thin slice of Kliq's Communities module: a signed-in user creates a community (and becomes its owner), people list and join communities, the owner creates a text channel inside it, and members post and read messages in that channel. Only two roles are exercised, owner and member. It is deliberately small so later tickets (T00006+) can add the rest of the module without reworking it. Left for later tickets: custom roles/permissions and moderation, announcement and private channels, topic categories, invitations/approval, community and channel update/delete, leave and remove-member, live channel delivery beyond T00004's mechanism, and every other SRS domain (group chat, message interactions, notifications, search, media, Jam, admin).

## 2. Project Facts That Matter

- Evidence aliases, all relative to `.agents/workspace/guides/kliq/`; no Kliq code exists (graph 0 matches, no local repo): FR35 = `Functional Requirements/3.5 Communities and Channels.md`; ARCH414 = `System Architecture/4.14 Community Architectur.md`; ROLES = `System Overview/2.4 User Roles and Access.md`; STACK = `System Architecture/4.32 Recommended Initial Technology Stack.md`; SCOPE = `Introduction/1.5 Scope and Limitations.md`; API = `API Specification/API SPECIFICATION.md`; DBA = `Database Design and ERD Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md`; DBB = `Database Design and Entity-Relationship Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md`; RT = `Realtime Communication and Event Specification/REALTIME COMMUNICATION AND EVENT SPECIFICATION.md`; SEC = `Security Architecture and Threat Model/SECURITY ARCHITECTURE AND THREAT MODEL.md`; TEST = `Testing and Quality Assurance/TESTING AND QUALITY ASSURANCE.md`.
- Stack: Laravel + Sanctum + PostgreSQL, React/TypeScript/Vite web client, web-first — STACK:7-13, SCOPE:5,55.
- Community permissions are resource-scoped, separate from system roles, and enforced on the backend — ARCH414:22-30, ROLES:41-51.
- Both DB specs put `deleted_at` on `communities` and `channels` (DBA:536,608; DBB:690,758); spec B also lists FK constraints and soft deletion as design goals (DBB:58,62) and `BIGINT` ids with optional public ids (DBB:150-169).
- API is URL-versioned `/api/v1` (API:97-107); protected resources are authorized on the server (API:1409-1435); messages use cursor pagination (API:1453).
- The kit has no `kliq` profile, config, or blueprint (`grep -ril kliq .agents/rules .agents/config .agents/skills .agents/template .agents/blueprint AGENTS.md` → none); Laravel conventions below are the kit's `backend.md` pending T00001's decision.

## 3. Key Findings

- **Entry points (SRS endpoints in this slice):** `GET|POST /api/v1/communities` (API:688-698), `GET /api/v1/communities/{community}` (API:710-714), `POST /api/v1/communities/{community}/join` (API:734-738), `GET|POST /api/v1/communities/{community}/channels` (API:768-778), `GET|POST /api/v1/channels/{channel}/messages` (API:814-820).
- Tables: `communities`, `community_members`, `channels` — DBA:519-619, DBB:672-769. `channel_members` exists only for private channels (DBA:623-638, DBB:773-791), which is a later slice.
- The creator becomes the initial owner (FR35:19); membership carries a per-community `role` (DBA:577, DBB:730) with owner / admin(istrator) / moderator / member (DBA:568-575, DBB:721-728); this slice uses owner and member only.
- **Channel messages and the `messages` table:** spec B says `messages` carries both `conversation_id` and `channel_id` and channel messages reuse it (DBB:404-429, 795-818); the API also says a channel reuses the messaging architecture (API:812-822). Spec A's `messages` has only `conversation_id` (DBA:337-355) and no channel link anywhere (`channel_id` appears only in `channel_members`, DBA:631).
- Access rule: no channel content without permission (FR35:89-101, API:824); the final matrix is to be enforced through Laravel policies (SEC:442); tests must show private resources are blocked (TEST:500).
- FR 3.5 is cut off at line 137 (`#### 3.5.9 Memb`), so its membership-management section is missing from this copy (FR35:137).
- Realtime defines `private-conversation.{id}` (RT:184), `presence-community.{communityId}` (RT:214) and `community.*` / `channel.created` events (RT:574-579), but no channel for channel messages, although FR35:119 wants them delivered live.
- Cross-ticket: consumes T00001 (authenticated user, `/api/v1` base, error shape), T00003 (messages table, send/list message path), and T00004's broadcasting if live delivery is in scope.

## 4. Rules That Apply

- `conditional/backend.md` §1 (Query / Handler / Action), §2 (controllers and responses), §4 (domain route file, PascalCase controllers, FormRequests)
- `conditional/database.md` (real FKs, `deleted_at` soft deletes)
- `conditional/testing.md` (PHPUnit Feature and Schema tests; Vitest + Testing Library for the web client)
- `conditional/system-awareness.md` (scan before creating)
- `conditional/frontend.md` + `conditional/frontend-react.md` (web client), `conditional/ui-design.md` (community and channel screens)
- `conditional/realtime.md` only if Open Question 6 puts live channel delivery in this slice
- `core/security-baseline.md` (server-side authorization, scope every read and write to membership), `core/project-gate.md` §3

## 5. Risks

- The two DB specs disagree on community columns and values: `created_by`, `avatar_file_id`, `banner_file_id`, visibility `public|private|invite_only` and role `admin` (DBA:530-533, 539-547, 572) versus `owner_id`, `status`, visibility `public|private` and role `administrator` (DBB:685-687, 693-700, 725); a migration written from one contradicts the other.
- The `messages` table shape is shared with T00003 and the specs conflict on a channel link (DBA:337-355 vs DBB:404-429); both tickets must settle on one shape before either writes its migration.
- A `private` or `invite_only` community can exist in the data model while this slice has no invite or approval path (API:734-744, FR35:25-30), so such a community would be unjoinable, and every list, get and messages read must still hide it from non-members (TEST:500).
- The API's error shape `{success, message, error_code, errors, request_id}` (API:1344-1356) and its mention of API Resources (API:1761) differ from the kit's `['message' => ...]` and no-Resources rule (`core/project-gate.md` §3); this slice's responses depend on T00001's decision.
- The kit's feature-test recipe targets a disposable MySQL database (`conditional/testing.md:28-32`) while Kliq uses PostgreSQL (STACK:13), so the test-database setup needs deciding.

## 6. Open Questions

- Where does the Kliq code repo live and how is it scaffolded (candidate paths use the QueueMic-style `backend/` + `webapp/`, unconfirmed)? Kit conventions, the canonical DB spec and the SRS-vs-kit conflicts are T00001's questions.
- Who may create a community: any signed-in user or only when platform configuration allows it (FR35:9, ROLES:27,39)?
- Which `visibility` values exist in this slice, and what happens when someone joins a non-public community? FR 3.5.9 (membership management) is cut off at FR35:137, so those rules are unconfirmed.
- What does `GET /communities` return, public communities or the caller's memberships (API:688-692 is silent), and is a default `general` channel created with a community (FR35:132, ARCH414:16)?
- Do channel messages reuse `messages` with `channel_id` (spec B) or use another link (spec A has none)? This must be agreed with T00003, and the canonical DB spec is T00001's question.
- Is live delivery of channel messages part of this slice? The Realtime spec defines no channel for it (RT:179-215, 569-596), so it would extend T00004's mechanism.

<!-- Run history -->
