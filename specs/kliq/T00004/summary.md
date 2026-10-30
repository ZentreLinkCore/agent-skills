# Ticket Summary — Realtime Delivery Foundation

<!--
TEMPLATE: ticket-summary (summary.md — written by /webkit-summarize; read FIRST by later sessions, before task.md's
sources and instead of the old reports)
-->

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (kliq) |
| Feature | Realtime Delivery Foundation |
| Branch | `T00004` (base `origin/main`) |
| Spec | `spec.md` v1.0 — Done |
| Plan | `plan.md` rev 2 — Done (12/12 tasks) |
| Summary Run | v1 — 2026-10-30 — initial ticket compression |
| Sources | `spec.md` v1.0, `plan.md` rev 2, `task.md`, `verify.md` v1, `code-review.md` v1.1 |

---

## 1. Feature Purpose

The Realtime Delivery Foundation equips Kliq with live WebSocket communication for direct messaging, eliminating manual refresh and HTTP polling. It provides multi-broker broadcasting support (Laravel Reverb for local development and Pusher for production), exposes a Sanctum-protected channel authorization route on `/api/v1/broadcasting/auth`, broadcasts post-commit `message.sent` events, and integrates a singleton Laravel Echo client in the React webapp with client-side message deduplication, connection state indicators, typing indicators, and automatic reconnection synchronization (spec §1–§3).

---

## 2. Status

- **Specify:** Spec v1.0 Done · plan rev 2 Done (12/12 tasks) (`spec.md`, `plan.md`)
- **Implement:** 12/12 tasks executed (`plan.md`, `task.md`)
- **Verify:** ✅ PASS (v1) · 24/24 acceptance criteria satisfied with automated test evidence (`verify.md`)
- **Code review:** APPROVED (after fix pass v1.1) · 0 open findings (`code-review.md`)
- **Fix:** Fix pass v1.1 completed (Findings #1 and #2 resolved with regression tests) (`code-review.md`)
- **Ticket Status:** Done (Ready for merge) (`task.md`)

---

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `backend/composer.json` | M | backend | Added `pusher/pusher-php-server` dependency (plan TASK-01) | planned + changed |
| `webapp/package.json` | M | frontend | Added `laravel-echo` and `pusher-js` dependencies (plan TASK-01) | planned + changed |
| `backend/.env.example` | M | config | Declared Reverb and Pusher environment variables (plan TASK-02) | planned + changed |
| `backend/config/broadcasting.php` | A | backend | Configured Reverb, Pusher, log, and null drivers (plan TASK-03) | planned + changed |
| `backend/config/reverb.php` | A | backend | Configured Reverb server, client whisper acceptance, and scaling options | changed, not planned |
| `backend/routes/channels.php` | A | backend | Registered `conversation.{id}` authorization callback returning user identity (plan TASK-04) | planned + changed |
| `backend/bootstrap/app.php` | M | backend | Configured `withBroadcasting` route prefix `/api/v1` and Sanctum middleware (plan TASK-04) | planned + changed |
| `backend/routes/api.php` | M | backend | Mounted `/api/v1/broadcasting/config` route | changed, not planned |
| `backend/app/Http/Controllers/Messaging/BroadcastingConfigController.php` | A | backend | Exposes public broker credentials for dynamic client initialization (AC-73) | changed, not planned |
| `backend/app/Events/Messaging/MessageSent.php` | M | backend | Implemented `ShouldBroadcastNow`, `message.sent` broadcast name, explicit payload (plan TASK-05) | planned + changed |
| `backend/app/Handlers/Messaging/SendMessageHandler.php` | M | backend | Reused post-commit `MessageSent::dispatch($message)` dispatching (plan TASK-05) | planned + changed |
| `backend/tests/Feature/Messaging/BroadcastingConfigTest.php` | A | test | Feature tests for `/api/v1/broadcasting/config` endpoint | changed, not planned |
| `backend/tests/Feature/Messaging/ConversationChannelAuthorizationTest.php` | A | test | Verified private/presence channel authorization and forbidden states (plan TASK-04) | planned + changed |
| `backend/tests/Unit/Messaging/MessageSentPayloadTest.php` | A | test | Validated `broadcastWith` payload structure and sender profile formatting (plan TASK-05) | planned + changed |
| `backend/tests/Feature/Messaging/MessageSentBroadcastTest.php` | A | test | Verified event dispatch on private channel after message sending (plan TASK-06) | planned + changed |
| `backend/tests/Feature/Messaging/RealtimeDeliveryLifecycleTest.php` | A | test | End-to-end integration lifecycle test (plan TASK-12) | planned + changed |
| `webapp/app/echo.ts` | A | frontend | Singleton Laravel Echo client with Axios authorizer and `closeEcho` teardown (plan TASK-07) | planned + changed |
| `webapp/app/echo.test.ts` | A | test | Unit tests for Echo singleton initialization and teardown (plan TASK-07) | planned + changed |
| `webapp/src/module/messaging/hooks/useConversationChannel.ts` | A | frontend | React hook for channel subscription, deduplication, typing, and reconnection (plan TASK-08) | planned + changed |
| `webapp/src/module/messaging/hooks/useConversationChannel.test.ts` | A | test | Unit tests for subscription lifecycle and message events (plan TASK-08) | planned + changed |
| `webapp/src/module/messaging/components/ChatWindow.tsx` | M | frontend | Added connection badge, typing animation/bubble, message deduplication, and URL cleanup (plan TASK-09) | planned + changed |
| `webapp/src/module/messaging/components/ChatWindow.test.tsx` | M | test | Added tests for connection states, typing bubbles, deduplication, and URL revocation | changed, not planned |
| `webapp/src/module/home/components/MessagesView.tsx` | M | frontend | Connected `useConversationChannel` to update conversation order and live thread (plan TASK-10) | planned + changed |
| `webapp/src/module/home/components/MessagesView.realtime.test.tsx` | A | test | Integration tests for live arrival and conversation ordering (plan TASK-11) | planned + changed |
| `webapp/src/module/home/pages/HomePage.tsx` | M | frontend | Wired `useConversationChannel` and typing state across direct messaging desktop view | changed, not planned |
| `webapp/src/module/auth/context/AuthContext.tsx` | M | frontend | Integrated `closeEcho()` on logout and `auth:unauthorized` events (code-review Finding #1) | changed, not planned |
| `webapp/src/module/auth/context/AuthContext.test.tsx` | M | test | Added regression test verifying `closeEcho()` on logout (code-review Finding #1) | changed, not planned |
| `webapp/src/components/ui/attachmentUtils.ts` | A | frontend | Extracted `formatFileSize` and `getFileType` to isolate non-component exports | changed, not planned |
| `webapp/src/components/ui/AttachmentButton.tsx` | M | frontend | Refactored utility imports to satisfy Fast Refresh compiler rules | changed, not planned |
| `webapp/src/components/ui/EmojiPicker.tsx` | M | frontend | Converted mount listener to `useSyncExternalStore` | changed, not planned |
| `webapp/vite.config.ts` | M | config | Configured API proxying and fallback defines | changed, not planned |

---

## 4. Architecture Decisions

- **Broker Selection:** Environment-selected broker (Pusher in production, Reverb in local development) via `BROADCAST_CONNECTION` without client runtime auto-failover, preventing double-delivery bugs (spec §15 D-01).
- **Channel Authorization Mounting:** Mounted at `/api/v1/broadcasting/auth` with `['auth:sanctum', 'account.active']` middleware, unifying Bearer token and SPA cookie authentication (spec §15 D-02).
- **Explicit Payload Shaping:** Wire event name `'message.sent'` with explicit `DirectMessage` shaped payload and formatted ISO8601 timestamps, completely avoiding Eloquent model serialization leaks (spec §15 D-03).
- **Multi-Tier Deduplication:** Message deduplication by `message.id` inside `useConversationChannel` (via `Set` ref) and `ChatWindow` (`deduplicateMessages`), preventing duplicate rendering or React key collisions between HTTP POST responses and WebSocket events (spec §15 D-04).
- **Deferred Global Channels:** Deferred `private-user.{userId}` notification channel to T00023, keeping T00004 strictly scoped to conversation-level delivery (spec §15 D-05).
- **Single-Variable Frontend Env Topology:** Preserved `webapp/.env.example` single-variable invariant (`VITE_API_BASE_URL` per AC-73); client dynamically discovers broker configuration via `GET /api/v1/broadcasting/config` with local defaults (verify v1 Case 1).
- **Socket Lifecycle Teardown:** Explicit teardown of Echo socket singleton via `closeEcho()` in `AuthContext` on user logout and unauthorized session events (code-review v1.1 #1).
- **Blob Object URL Revocation:** Explicit revocation of attachment preview object URLs (`URL.revokeObjectURL`) upon message submit in `ChatWindow` to prevent memory leaks during long-lived chat sessions (code-review v1.1 #2).

---

## 5. Important Constraints

- **Zero Secret Exposure:** `reverb.secret` and `pusher.secret` are never exposed in API responses, logs, or client bundles (spec §13 / NFR-01).
- **Post-Commit Guarantees:** `MessageSent` broadcast is dispatched strictly after `DB::transaction()` commits in `SendMessageHandler` (spec §14 / NFR-02).
- **Environment Invariant:** `webapp/.env.example` holds only `VITE_API_BASE_URL`; Vite proxies `/api`, `/sanctum`, and `/storage` (spec §4 / AC-73).
- **Channel Membership Check:** Channel authorization verifies membership against the `conversation_members` table; returning an identity array (`id`, `username`) authorizes both `private-` and `presence-` channels (spec §14).
- **Socket Teardown on Logout:** Sockets must disconnect upon user logout via `closeEcho()` (code-review v1.1 #1).

---

## 6. Open Items

None. All 24 acceptance criteria are met, 0 blocker/required findings exist, and all review findings are fixed and verified.

**Optional, not scheduled:** None.

---

## 7. Future Improvements

- **User Online Status & Presence Channels:** `presence-conversation.{id}` tracking and member online indicators deferred to T00009 (spec §4 Not Included).
- **Global User Notification Channel:** `private-user.{userId}` for direct message push notifications and badge increments deferred to T00023 (spec §4 Not Included).
- **Read Receipts:** Granular per-member read status events (`message.read`) deferred to T00010 (spec §4 Not Included).
- **Offline Message Queuing:** Service worker caching and background synchronization for offline messaging (spec §4 Not Included).

---

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.0 | Done | Exact API contracts, acceptance criteria, wire formats, and assumptions |
| [plan.md](./plan.md) | rev 2 | Done | Implementation task breakdown, build order, and verification criteria |
| [verify.md](./verify.md) | v1 | ✅ PASS | Adversarial verification evidence and automated test run results |
| [code-review.md](./code-review.md) | v1.1 | APPROVED | Senior developer code quality findings and fix verification records |
| [task.md](./task.md) | — | Done | Execution stage milestones, tracker tasks, and run log history |

<!-- Run history -->
- v1 — 2026-10-30 — Initial ticket summary compression

