# Touched Files — Direct Messaging Basics (1:1, text only, request/response)

| Field | Value |
| --- | --- |
| Ticket | T00003 (kliq) |
| Context Run | v1 — 2026-10-26 |

Evidence paths are relative to `.agents/workspace/guides/kliq/`; short forms as in `context.md` §2. All paths under `backend/` and `webapp/` are candidates in the QueueMic-style layout, repo location unconfirmed.

## 1. Modify

None.

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `backend/routes/api/messaging.php` (+ one loader line in the `routes/api.php` orchestrator) | no Kliq code exists; per-domain route file as the kit does (`conditional/backend.md:101`) | `ls backend` → absent; `grep -c -i kliq graphify-out/graph.json` → 0 |
| `backend/app/Http/Controllers/Messaging/` (conversation and message controllers) | no Kliq code exists; PascalCase domain folder (`conditional/backend.md:99`), domain named in `Arch/4.6 Domain Modules.md:9` | `ls backend` → absent |
| `backend/app/Http/Requests/` (create-conversation and send-message requests) | no Kliq code exists; only if FormRequests are adopted for Kliq (T00001 question) | `ls backend` → absent |
| `backend/app/Queries/Messaging/` (get conversation, list history by cursor; list conversations if Open Question 2 says yes) | no Kliq code exists; reads go in Queries (`conditional/backend.md:14`) | `ls backend` → absent |
| `backend/app/Handlers/Messaging/` (create-or-get direct conversation, send text message) | no Kliq code exists; writes go in Handlers inside a transaction (`conditional/backend.md:15`) | `ls backend` → absent |
| `backend/app/Models/` (Conversation, ConversationMember, Message) | no Kliq code exists | `ls backend` → absent |
| `backend/database/migrations/` (conversations, conversation_members, messages) | no Kliq code exists | `ls backend` → absent |
| `webapp/src/` messaging feature: api module and conversation view (only if Open Question 4 includes a screen) | no Kliq code exists | `ls webapp` → absent |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `FR/3.3 Messaging.md:5-43,45-58,202-214,253-267` | conversation access, send flow, message types, history, messaging security | the slice's requirements |
| `Arch/4.13 Messaging Architecture.md:5-37` | send flow and the database-as-record rule | defines the write order and the T00004 handoff point |
| `API:352-431,468-503` | conversation and message endpoints | the slice's endpoints |
| `API:1307-1356,1409-1453,1485-1511,1515-1522` | envelopes, authorization, cursor paging, rate limits, idempotency | shared response and protection rules |
| `DB-A:270-373,1191-1220` and `DB-B:314-380,404-448,1411-1478,1498-1512` | conversations, members, messages, indexes, transaction | both versions must be read; they differ (context §5) |
| `RT:179-190,296-351` | `MessageSent` / `message.sent` and the conversation channel | handoff contract only, built by T00004 |
| `.agents/rules/conditional/backend.md` §1–§2, `database.md`, `testing.md` | architecture, schema and test rules | binding patterns for the backend files |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `.agents/workspace/guides/kliq/**` | the SRS is the source of truth, read-only |
| this repo's `app/`, `resources/`, `routes/`, `database/` | SubHRMS, a different product; its messaging is not Kliq's |
| `.agents/rules/**` | kit rules; a needed change is a kit decision, not this ticket |
| `.agents/specs/kliq/T00001/`, `T00002/`, `T00004/`, `T00005/` | other tickets' folders |
| `users` table, login and profile code (owned by T00001 / T00002) | consumed through `sender_id` and `user_ids` only |
| realtime wiring: `MessageSent` broadcast, channel authorization, Echo client, provider config (owned by T00004) | this slice is request/response only |
| group-conversation roles, reactions, threads, mentions, read states, attachments (tables and endpoints) | later tickets |
| mobile and desktop clients | deferred (`Introduction/1.5 Scope and Limitations.md:55`) |
| `vendor/`, `node_modules/` | generated or vendored |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `backend/tests/Feature/Messaging/<Subject>Test.php` | new (none exist, no Kliq code) | endpoints: status codes, validation, the transaction's writes, member passes and non-member gets 403 (`conditional/testing.md:22`, `API:1409-1432`) |
| `backend/tests/Feature/Messaging/<Table>SchemaTest.php` | new | conversations, conversation_members, messages tables, columns and indexes (`conditional/testing.md:23`) |
| `backend/tests/Unit/<Class>Test.php` | new, if an Action holds pure logic | inputs → outputs (`conditional/testing.md:21`) |
| `webapp` component tests (Vitest + React Testing Library) | new, only if Open Question 4 includes a screen | the conversation view (`QA:1787-1788`) |

Framework per the SRS: PHPUnit with Laravel HTTP tests, Vitest with React Testing Library, optional Playwright end to end (`QA:1781-1792`). The kit's SubHRMS disposable-database base class (`conditional/testing.md:22,31`) is MySQL-based and Kliq is PostgreSQL (`Arch/4.32 Recommended Initial Technology Stack.md:13`), so Kliq needs its own test base class.
