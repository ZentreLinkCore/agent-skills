# Touched Files — Realtime Delivery Foundation

| Field | Value |
| --- | --- |
| Ticket | T00004 (kliq) |
| Context Run | v1 — 2026-10-26 |

## 1. Modify

None. No Kliq code exists; the one future edit to another ticket's code is listed under Do NOT Touch.

## 2. Create (candidate)

Paths use the QueueMic-style `backend/` + `webapp/` layout; the repo location is unconfirmed (context.md §6).

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `backend/config/broadcasting.php`, `backend/.env.example` (`BROADCAST_CONNECTION`, `PUSHER_*`) | provider connections and keys (`3.26…:155-162`) | `grep -c -i kliq graphify-out/graph.json` → 0; `find /Users/macbookpro/Desktop/app/projects -maxdepth 5 -iname '*kliq*'` outside `.agents/docs` → 0 |
| `backend/routes/channels.php` | authorizes `private-conversation.{conversationId}` by membership (`API…:1696`, `REALTIME…:205`) | same → no Kliq repo |
| `backend/app/Events/Messaging/MessageSent.php` | provider-independent domain event with an explicit payload (`REALTIME…:104-119,329-353`) | same → no Kliq repo |
| `backend/app/Queries/Messaging/` (membership check) | only if T00003 ships no conversation-membership read to reuse | same → no Kliq repo |
| `webapp/app/echo.ts` | the single shared Echo instance (`.agents/rules/conditional/realtime.md:27`) | same → no Kliq repo |
| `webapp/src/module/messaging/hooks/useConversationChannel.ts` | subscribe, dedupe, unsubscribe on unmount, connection state (`REALTIME…:846-867,1044-1072`) | same → no Kliq repo |
| `webapp/.env.example` | public realtime key for the client (`3.26…:168-173`) | same → no Kliq repo |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `.agents/workspace/guides/kliq/Realtime Communication and Event Specification/REALTIME COMMUNICATION AND EVENT SPECIFICATION.md:5-207,258-355,846-919,1044-1072,1100-1196` | overview, channels, authorization, `message.sent`, dedupe/ordering, connection, provider, failure | the whole slice is defined here |
| `.agents/workspace/guides/kliq/System Architecture/4.11 Realtime Communication Architecture.md:1-55`, `4.12 Realtime Provider Strategy.md:1-35`, `4.24 API and Realtime Relationship.md:1-58` | provider, event model and API/realtime split | architectural rules the spec must follow |
| `.agents/workspace/guides/kliq/Functional Requirements/3.8 Notifications and Real-Time Updates.md:220-277,351-424` | channel scoping, connection recovery, provider fallback, idempotency | functional wording for the same slice |
| `.agents/workspace/guides/kliq/Functional Requirements/3.26 System Configuration and Environment Management.md:155-173` | broadcast env keys and public configuration | env contract |
| `.agents/workspace/guides/kliq/Database Design and ERD Specification/…:303-327` and `…Entity-Relationship Specification/…:343-367` | `conversation_members` in both DB specs | membership source for channel authorization |
| `.agents/rules/conditional/realtime.md:20-28` | the kit's broadcasting and Echo rules | applies to the backend event, channel auth and Echo client |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `.agents/workspace/guides/kliq/**` | SRS source of truth; read-only |
| SubHRMS `config/broadcasting.php`, `routes/channels.php`, `resources/views/web/app/echo.ts`, `app/Events/Messages/MessageSent.php` | a different product with its own realtime setup (name collision with Kliq's `MessageSent` is coincidental) |
| `.agents/rules/**` | kit rules; `realtime.md` has no Kliq column, which is reported, not edited |
| Message-send route, controller and Handler for `POST …/messages` | owned by T00003; the one `MessageSent` dispatch after commit is a spec decision between T00003 and T00004 |
| Sanctum/auth setup | owned by T00001; channel authorization only consumes the authenticated user |
| Typing, presence, read-state, reaction/edit/delete events; `private-user`, community and Jam channels | later tickets (T00006+) |
| `.agents/specs/kliq/T00001`, `T00002`, `T00003`, `T00005` | other tickets' folders |
| Mobile and desktop clients; `vendor/`, `node_modules/` | web-first scope (`Introduction/1.5 Scope and Limitations.md:55`); generated code |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `backend/tests/Feature/Messaging/ConversationChannelAuthorizationTest.php` | new — needs a disposable PostgreSQL (the recipe at `.agents/rules/conditional/testing.md:31` is MySQL) | member allowed, non-member rejected (`Testing and Quality Assurance/…:944-963`) |
| `backend/tests/Feature/Messaging/MessageSentBroadcastTest.php` | new | event dispatched after commit on the right channel with the agreed payload (`Testing…:1008-1026`, `.agents/rules/conditional/realtime.md:28`) |
| `backend/tests/Unit/Messaging/MessageSentPayloadTest.php` | new | payload mapping without the database, no tokens or internal fields (`.agents/rules/conditional/testing.md:21`) |
| `webapp/src/module/messaging/hooks/useConversationChannel.test.ts` | new — no frontend runner yet; the implementing skill sets up Vitest (`testing.md:45-47`) | duplicate events ignored, unsubscribe on unmount (`Testing…:967-980`) |

SRS Testing chapter names PHPUnit (`Testing and Quality Assurance/TESTING AND QUALITY ASSURANCE.md:1781`), Vitest + React Testing Library (`:1787-1788`) and Playwright or equivalent (`:1792`).
