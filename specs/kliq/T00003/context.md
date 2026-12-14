# Ticket Context — Direct Messaging Basics (1:1, text only, request/response)

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00003 (kliq) |
| Feature | Direct messaging basics (1:1, text only, request/response) |
| Request | /webkit-context T00001–T00005 for the Kliq docs in .agents/workspace/guides/kliq (user planning to build Kliq through specs; first 5 tickets as small slices so T00006+ can be added) — slice: direct messaging basics (1:1, text only, request/response) |
| Context Run | v1 — 2026-10-26 — initial |
| Graphify | absent — graphify-out/graph.json indexes SubHRMS only (0 "kliq" matches), no Kliq code exists · commands: none |

---

## 1. Purpose (as requested)

Let an authenticated user start (or reopen) a one-to-one conversation with another user, send text messages in it, and read its history page by page, through the versioned REST API; the message is stored in PostgreSQL as the authoritative record. Pushing the new message to the other participant live is T00004's slice, and this slice must stand without it. Left for later tickets: realtime push, group conversations, reactions, replies/threads, mentions, edit/delete, read receipts, typing, presence, attachments, notifications.

## 2. Project Facts That Matter

- Evidence paths are relative to `.agents/workspace/guides/kliq/` (the Kliq SRS); no Kliq code exists yet (`ls backend webapp` at the repo root → absent). Short forms: `FR/` = `Functional Requirements/`, `Arch/` = `System Architecture/`, `API` = `API Specification/API SPECIFICATION.md`, `RT` = `Realtime Communication and Event Specification/REALTIME COMMUNICATION AND EVENT SPECIFICATION.md`, `DB-A` = `Database Design and ERD Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md` (Chapter 5), `DB-B` = `Database Design and Entity-Relationship Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md` (Chapter 9), `QA` = `Testing and Quality Assurance/TESTING AND QUALITY ASSURANCE.md`.
- Stack: Laravel + Sanctum, PostgreSQL, React/TypeScript/Vite web — `Arch/4.32 Recommended Initial Technology Stack.md:7-13`; web first — `Introduction/1.5 Scope and Limitations.md:55`.
- URL-versioned REST base `/api/v1`; protected endpoints require authentication — `API:99-107,132`.
- Source of truth: messages live in PostgreSQL; realtime only notifies — `Arch/4.30 Architectural Source-of-Truth Rules.md:9`, `Arch/4.13 Messaging Architecture.md:35-37`.
- Backend domain name for this slice is `Messaging` — `Arch/4.6 Domain Modules.md:9`; code layout follows the kit (Query / Handler / Action, no `app/Domain/`) — `conditional/backend.md:7,14-16`.
- Ids are numeric in every API and event example (`user_ids: [25]`, `/conversations/100`) and spec B states `BIGINT` — `API:382,479`, `DB-B:153`.
- Soft deletion (`deleted_at`) on conversations and messages in both DB specs — `DB-A:289,352`, `DB-B:329,424`.

## 3. Key Findings

- **Entry points:** `POST /api/v1/conversations` (body `type: direct`, `user_ids`), `GET /api/v1/conversations/{conversation}`, `GET /api/v1/conversations/{conversation}/messages` (`limit`, `cursor`), `POST /api/v1/conversations/{conversation}/messages` (`type: text`, `content`) — `API:374-384,401,473-485,493-503`. `GET /api/v1/conversations` (list) also exists — `API:357-367` — and is Open Question 2.
- **Conversation shape:** `conversations` (`id, type, title, created_by`, timestamps, `deleted_at`; `type` is `direct` or `group`) plus `conversation_members` (`conversation_id, user_id, role, joined_at, left_at`); participants are never stored on the conversation itself — `DB-A:281-299,308-319`, `DB-B:321-339,350-360`.
- **Message shape:** `messages` (`conversation_id, sender_id, parent_message_id, type, content, metadata, edited_at, deleted_at`, timestamps); a sent message returns id, conversation id, sender id, content, created time, type, optional metadata; this slice uses `type = text` only — `DB-A:342-355`, `DB-B:411-425,438`, `FR/3.3 Messaging.md:35-43,49`.
- **Write flow:** authenticate → authorize → validate → store → commit; creating a conversation is one transaction (create conversation, add creator, add members) — `Arch/4.13 Messaging Architecture.md:18-22`, `DB-B:1504-1512`.
- **Authorization:** membership is verified before sending or returning messages, non-members get 403, and the frontend never decides — `FR/3.3 Messaging.md:19,259-260`, `API:1409-1432`; message sending is rate-limited at "Moderate" — `API:1496,1506`; `Idempotency-Key` on message submission is described as optional — `API:1519-1522`.
- **History:** cursor pagination is preferred for messages; never load a whole conversation — `API:485,1453`, `DB-A:1195-1197`, `FR/3.3 Messaging.md:206`; supporting composite index `messages(conversation_id, created_at)` — `DB-B:1460`.
- **Response envelope:** success `{success, message, data}`, collection `{success, data, meta.next_cursor}`, error `{success:false, message, error_code, errors, request_id}` — `API:1311-1332,1344-1356`.
- **Handoff to T00004:** after commit the backend raises `MessageSent` (wire name `message.sent`) on channel `private-conversation.{conversationId}`; the payload carries id, conversation_id, sender_id, type, content, created_at; persistence comes before delivery — `Arch/4.13 Messaging Architecture.md:25`, `RT:184,312-325,334-349`. T00005 may reuse this message path — `DB-B:797-806`.

## 4. Rules That Apply

- `conditional/backend.md` §1–§2 — Query/Handler/Action, thin controllers, no API Resources; §4 (React) only as a reference for route files and FormRequests.
- `conditional/database.md` §1, §3 — conversations, members, messages migrations (the (React) direction matches the SRS: real FKs, soft deletes; whether it binds Kliq is T00001's question).
- `conditional/testing.md` "Every Code Change Ships With a Test" — backend feature and schema tests.
- `conditional/system-awareness.md` — scan models, migrations and routes before creating them.
- `core/security-baseline.md` — validate every input, authorize on the server, scope reads and writes to membership.
- `core/project-gate.md` §3 — controllers, Queries and Handlers shape, response style.
- `conditional/frontend.md`, `frontend-react.md`, `ui-design.md` — only if Open Question 4 puts a web screen in this slice.

## 5. Risks

- The two DB specs disagree on this slice's tables: `messages.channel_id` exists only in B (`DB-B:415,427` vs `DB-A:342-355`), and `conversation_members.last_read_at` only in A (`DB-A:316` vs `DB-B:350-360`, where read states are a separate table `DB-B:563`); under B `conversation_id` is effectively optional and needs an ownership check.
- SRS response style conflicts with the kit: the SRS error and success envelopes and its API Resources allowance (`API:1311-1356,1761`) vs the kit's no-API-Resources, `['message' => …]` error shape (`conditional/backend.md:60`); these are the first controllers to hit it, and the decision is T00001's.
- "Sending a message" in FR includes generating and delivering the real-time event (`FR/3.3 Messaging.md:32-33`), but realtime is cut to T00004: this slice's spec must say a send succeeds with no event, or two tickets will own the dispatch point (`Arch/4.13 Messaging Architecture.md:22-25`).
- Neither DB spec constrains one direct conversation per user pair; the only stated uniqueness is a user once per conversation (`DB-B:375`, none in `DB-B:1485-1492`), so concurrent creates could produce duplicate DMs.
- The web client's auth mechanism is open (`API:158-162`) while the kit's (React) convention is a stateful Sanctum session (`conditional/backend.md:98`); it decides how this slice's endpoints are called and tested (T00001).

## 6. Open Questions

- Where will the Kliq code repo live and how is it scaffolded (candidate paths here are the QueueMic-style `backend/` + `webapp/`, unconfirmed)? Kit conventions that bind Kliq, the canonical DB spec and the SRS-vs-kit decisions are T00001 context §6.
- Is "list my conversations" (`GET /api/v1/conversations`, `API:357-367`, FR-MSG-001 `FR/3.3 Messaging.md:273`) in this slice, or is a DM opened only by the other user's id?
- Should `POST /api/v1/conversations` with `type: direct` return the existing DM between the two users or always create one? The SRS lists "creating" and "opening an existing" conversation separately (`FR/3.3 Messaging.md:11-12`) without a rule.
- Is a web screen part of this slice, or backend (API + tests) first?
- History paging defaults: order, default and maximum `limit`? The SRS shows only `limit=50` as an example (`API:479`).
- Is `Idempotency-Key` required on message send in this slice, or left optional (`API:1519`)?

<!-- Run history -->
