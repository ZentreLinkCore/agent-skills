# Ticket Context — Realtime Delivery Foundation

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (kliq) |
| Feature | Realtime delivery foundation |
| Request | /webkit-context T00001–T00005 for the Kliq docs in .agents/workspace/guides/kliq (user planning to build Kliq through specs; first 5 tickets as small slices so T00006+ can be added) — slice: realtime delivery foundation |
| Context Run | v1 — 2026-10-26 — initial |
| Graphify | absent — graphify-out/graph.json indexes SubHRMS only (0 "kliq" matches), no Kliq code exists · commands: none |

---

## 1. Purpose (as requested)

Wire the realtime layer so a direct message saved by the T00003 slice reaches the other members of that conversation live: the Echo client and provider (Pusher primary, Reverb for development), backend authorization of the private conversation channel, a provider-independent `MessageSent` event broadcast after the save commits, and a client subscription that survives duplicates and shows connection state. The REST API stays the authority; realtime only distributes what it already saved. Left for later tickets: typing, presence, read states, message update/delete/reaction events, the user private channel and notifications, group/community/Jam channels.

## 2. Project Facts That Matter

- Evidence paths are relative to `.agents/workspace/guides/kliq/` (the Kliq SRS) unless they start with `.agents/`; no Kliq code exists — `find /Users/macbookpro/Desktop/app/projects -maxdepth 5 -iname '*kliq*'` outside `.agents/docs` → 0 hits.
- Stack: Pusher in production, Laravel Reverb as the development alternative; client is React + TypeScript + Vite with Laravel Echo and Pusher JS — `System Architecture/4.32 Recommended Initial Technology Stack.md:16-18`, `System Architecture/4.3 Client Layer.md:7-12`.
- API = command + persistent state; realtime = event distribution only — `System Architecture/4.24 API and Realtime Relationship.md:32-34`.
- Environment keys: `BROADCAST_CONNECTION=pusher`, `PUSHER_APP_KEY/SECRET/ID`; secrets never committed, the public realtime key may reach clients — `Functional Requirements/3.26 System Configuration and Environment Management.md:155-162,168-173`.
- Kit gap: the kit's realtime setups cover SubHRMS and QueueMic only, and for a React project say realtime "is a spec decision" — `.agents/rules/conditional/realtime.md:9,18`. No `kliq` row or config exists; T00001 owns that question.

## 3. Key Findings

- **Entry point:** `POST /api/v1/conversations/{conversation}/messages` saves the message, then `MessageSent` is broadcast on `private-conversation.{conversationId}` — `Realtime Communication and Event Specification/REALTIME COMMUNICATION AND EVENT SPECIFICATION.md:301-318`, `API Specification/API SPECIFICATION.md:493` (the endpoint itself is T00003's).
- Subscribing requires backend authorization: the user must be a member of the conversation, even if they know the channel id — `REALTIME…:179-205,962-968`, `Security Architecture and Threat Model/SECURITY ARCHITECTURE AND THREAT MODEL.md:489`. Membership lives in `conversation_members` — DB spec A §5.9 (`Database Design and ERD Specification/…SPECIFICATION.md:303-327`), DB spec B §9.11 (`Database Design and Entity-Relationship Specification/…SPECIFICATION.md:343-367`); the table name is the same in both.
- Domain event `MessageSent`, wire name `message.sent`; it is dispatched only after the database commit, and a failed broadcast leaves the message valid (clients refetch through the API) — `REALTIME…:325,1181-1196`, DB spec A `:1321-1323`, DB spec B `:1537-1539`.
- Provider independence: domain event → broadcasting layer → Pusher or Reverb, no provider logic inside domain services — `System Architecture/4.12 Realtime Provider Strategy.md:3-22`, `REALTIME…:98,117-119`.
- Client duties: deduplicate by message id/event id, order by id and server timestamp, expose connection states (connected/connecting/reconnecting/disconnected/failed), keep REST working while offline — `REALTIME…:846-867,905-919,1044-1072`.
- On reconnect the client re-authenticates private channels, re-subscribes and fetches missed persistent data — `Functional Requirements/3.8 Notifications and Real-Time Updates.md:353-364`.
- Payloads carry no tokens, secrets or internal metadata — `REALTIME…:972-986`.
- **Depends on:** T00001 (authenticated user for channel auth) and T00003 (the saved message and conversation membership). Consumed later by typing, presence, read-state, community and Jam tickets, which reuse the channel auth and the Echo client.

## 4. Rules That Apply

- `.agents/rules/conditional/realtime.md` §2 — authorize every private channel with the REST rule, explicit `broadcastWith()`, broadcast after commit, event name is a contract, one shared Echo instance, tests for dispatch and for auth both ways (`:23-28`); its §1 setups are SubHRMS/QueueMic only.
- `.agents/rules/conditional/backend.md`, `database.md` (read of `conversation_members` only), `testing.md`, `system-awareness.md` before creating files.
- `.agents/rules/conditional/frontend.md` + `frontend-react.md` — the Echo client and subscription hook.
- `.agents/rules/core/security-baseline.md` (server-side authorization, no tokens in payloads), `.agents/rules/core/project-gate.md` §3 (thin controllers, Handlers, no API Resources).

## 5. Risks

- The SRS states the provider setup four ways: Pusher = production / Reverb = development (`4.12…:16-19`), Pusher primary everywhere with Reverb as fallback (`4.12…:28-31`), Reverb as "Development Realtime Alternative" (`4.32…:17`), and client failover to Reverb on connection failure (`REALTIME…:1104-1119`, `3.8…:391-405`); a wrong pick changes env keys, channel registration and client code.
- Runtime failover conflicts with the kit's only verified setup, a manual kill switch with no runtime fallback (`.agents/rules/conditional/realtime.md:16`), and brings the double-delivery risk the SRS itself warns about (`REALTIME…:1115-1117`, `Deployment Architecture and Release Management/…:511-513`).
- The event contract is written four ways: nested `message{}` payload (`REALTIME…:334-350`), envelope with `event_id`/`occurred_at`/`resource`/`data` (`REALTIME…:929-939`), `resource_id` as `msg_123` (`3.8…:415-421`), and `message.created` with a flat `message_id` (`Testing and Quality Assurance/TESTING AND QUALITY ASSURANCE.md:924,1842-1848`); event names are contracts, so tests may be written against the wrong one.
- The dispatch must sit in T00003's send path after the commit (`.agents/rules/conditional/realtime.md:25`), so T00004 edits T00003's code; order and ownership of that one line must be fixed in the spec.
- SRS says payloads use "API Resources or dedicated event payload transformers" (`REALTIME…:986`) and API spec line 1761 says the same; the kit bans API Resources (`.agents/rules/core/project-gate.md` §3), so payloads need an explicit transformer.

## 6. Open Questions

- Which provider setup is authoritative: environment-selected (Pusher prod / Reverb dev), Pusher everywhere with Reverb as fallback, or runtime client failover? Is the "provider-independent layer" only Laravel's `BROADCAST_CONNECTION` switch (`3.26…:155`) or a custom abstraction? `3.26` lists only Pusher keys, no Reverb keys.
- Which route authorizes channels (Laravel's default `/broadcasting/auth` or one under `/api/v1`), and how does the web client authenticate it with T00001's Sanctum token? The API spec only says channel authorization lives in the broadcasting config (`API…:1720`).
- Which event name and payload shape binds: `message.sent` vs `message.created`, nested vs envelope, integer vs `msg_` ids?
- Are the connection-state UI and the reconnect catch-up refetch in this slice or a later ticket?
- Is `private-user.{userId}` (`REALTIME…:149-175`) needed for the foundation, or deferred with notifications?
- Where does the Kliq code repo live and how is it scaffolded (candidates: QueueMic-style `backend/` + `webapp/`, unconfirmed)? Kit gaps, canonical DB spec and SRS-vs-kit conflicts are T00001's questions.

<!-- Run history -->
