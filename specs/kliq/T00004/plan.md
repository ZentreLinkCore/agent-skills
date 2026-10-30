# Implementation Plan — Realtime Delivery Foundation

<!--
TEMPLATE: implementation-plan (written by /webkit-specify beside spec.md; executed by /webkit-implement)
Ticket: T00004 (kliq)
Feature: Realtime Delivery Foundation
Based on Spec Version: 1.0
-->

## Metadata

| Field | Value |
| --- | --- |
| Project Name | kliq |
| Ticket Number | T00004 |
| Feature Name | Realtime Delivery Foundation |
| Specification | `.agents/specs/kliq/T00004/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 2 |
| Created Date | 2026-10-29 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `kliq` (Laravel 11 backend in `backend/` + React 19 web application in `webapp/`) |
| Backend | Laravel 11.x, PHP 8.3+, `app/Events/Messaging/`, `app/Handlers/Messaging/`, `routes/channels.php` |
| Frontend | React 19.x, TypeScript 5.x / 6.x, Vite 6.x / 8.x, module structure `webapp/src/module/messaging/` |
| HTTP client | `webapp/app/axios/axiosInstance.ts` (axios with `withCredentials: true`, CSRF protection, base URL handling) |
| State | React hooks and local component state (`useConversationChannel`, `MessagesView.tsx`) |
| Database conventions | PostgreSQL (`pgsql`), soft deletes, real foreign keys (`foreignId()->constrained()`), `user_id`, `conversation_id` |
| Design system | `webapp/src/components/ui/` with semantic design tokens (`--color-kliq-*`) |
| Reference implementation | `backend/app/Handlers/Messaging/SendMessageHandler.php` & `webapp/src/module/messaging/components/ChatWindow.tsx` |
| Checks | Backend: `vendor/bin/pint --test` · Frontend: `npm run lint` & `npm run typecheck` · Build: `node .agents/scripts/check-changed.mjs` |
| Tests | Backend: `php artisan test --filter=Messaging` (using `DisposableDatabaseTestCase` on `kliq_test`) · Frontend: `npm test -- --run` |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| `backend/config/broadcasting.php` | `ls backend/config/broadcasting.php` | None | CREATE — provides configuration for Pusher, Reverb, log, and null broadcast drivers |
| `backend/routes/channels.php` | `ls backend/routes/channels.php` | None | CREATE — defines `conversation.{conversationId}` private channel authorization rule |
| `backend/bootstrap/app.php` | `backend/bootstrap/app.php` | Exists | EXTEND — register channel routing and configure broadcast authentication route under `/api/v1/broadcasting/auth` |
| `backend/app/Events/Messaging/MessageSent.php` | `backend/app/Events/Messaging/MessageSent.php` | Exists (plain event stub from T00003) | EXTEND — implement `ShouldBroadcastNow`, define `broadcastOn`, `broadcastAs`, and explicit `broadcastWith` |
| `backend/app/Handlers/Messaging/SendMessageHandler.php` | `backend/app/Handlers/Messaging/SendMessageHandler.php` | Exists | REUSE — already dispatches `MessageSent::dispatch($message)` post-transaction-commit |
| `backend/app/Models/ConversationMember.php` | `backend/app/Models/ConversationMember.php` | Exists | REUSE — query membership for channel authorization in `channels.php` |
| `webapp/app/echo.ts` | `ls webapp/app/echo.ts` | None | CREATE — singleton Echo client with `axiosInstance` authorizer |
| `webapp/src/module/messaging/hooks/useConversationChannel.ts` | `ls webapp/src/module/messaging/hooks/` | None | CREATE — subscription management, message deduplication, and connection state tracking |
| `webapp/src/module/messaging/components/ChatWindow.tsx` | `webapp/src/module/messaging/components/ChatWindow.tsx` | Exists | EXTEND — add connection state badge in header and auto-scroll handling |
| `webapp/src/module/home/components/MessagesView.tsx` | `webapp/src/module/home/components/MessagesView.tsx` | Exists | EXTEND — wire `useConversationChannel` to update message stream and conversation preview |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `backend/composer.json` | Modify | TASK-01 | FR-01 |
| 2 | `webapp/package.json` | Modify | TASK-01 | FR-04 |
| 3 | `backend/.env.example` | Modify | TASK-02 | FR-01 |
| 4 | `webapp/.env.example` | Modify | TASK-02 | FR-04 |
| 5 | `backend/config/broadcasting.php` | Create | TASK-03 | FR-01 |
| 6 | `backend/routes/channels.php` | Create | TASK-04 | FR-02 |
| 7 | `backend/bootstrap/app.php` | Modify | TASK-04 | FR-02 |
| 8 | `backend/tests/Feature/Messaging/ConversationChannelAuthorizationTest.php` | Create | TASK-04 | FR-02, AC-04, AC-05, AC-06 |
| 9 | `backend/app/Events/Messaging/MessageSent.php` | Modify | TASK-05 | FR-03 |
| 10 | `backend/tests/Unit/Messaging/MessageSentPayloadTest.php` | Create | TASK-05 | FR-03, AC-09, AC-10 |
| 11 | `backend/tests/Feature/Messaging/MessageSentBroadcastTest.php` | Create | TASK-06 | FR-03, AC-07, AC-08, AC-24 |
| 12 | `webapp/app/echo.ts` | Create | TASK-07 | FR-04 |
| 13 | `webapp/app/echo.test.ts` | Create | TASK-07 | FR-04, AC-11, AC-12, AC-13 |
| 14 | `webapp/src/module/messaging/hooks/useConversationChannel.ts` | Create | TASK-08 | FR-05 |
| 15 | `webapp/src/module/messaging/hooks/useConversationChannel.test.ts` | Create | TASK-08 | FR-05, AC-14, AC-15, AC-16, AC-17 |
| 16 | `webapp/src/module/messaging/components/ChatWindow.tsx` | Modify | TASK-09 | FR-07, AC-21, AC-22 |
| 17 | `webapp/src/module/home/components/MessagesView.tsx` | Modify | TASK-10 | FR-06, AC-18, AC-19, AC-20 |
| 18 | `webapp/src/module/home/components/MessagesView.realtime.test.tsx` | Create | TASK-11 | FR-06, AC-18, AC-19, AC-20 |
| 19 | `backend/tests/Feature/Messaging/RealtimeDeliveryLifecycleTest.php` | Create | TASK-12 | SC-01..06, AC-01..24 |

---

## 4. Phase 1 — Preparation

- **Goal:** Install required broadcasting dependencies and configure environment variables on backend and frontend.
- **Exit check:** Dependencies present in `composer.json` and `package.json`; env templates declare all broadcasting keys.

- [x] **TASK-01 — Add broadcasting package dependencies**
  - **Files:** `backend/composer.json` (Modify), `webapp/package.json` (Modify)
  - **Change:** Add `"pusher/pusher-php-server": "^7.2"` to `backend/composer.json` require section; add `"laravel-echo": "^2.3.4"` and `"pusher-js": "^8.4.0"` to `webapp/package.json` dependencies.
  - **Test:** None — dependency declarations; verified by package install.
  - **Covers:** FR-01, FR-04
  - **Depends on:** None
  - **Done when:** `composer.json` contains `pusher/pusher-php-server` and `package.json` contains `laravel-echo` and `pusher-js`.

- [x] **TASK-02 — Declare realtime environment variables in env examples**
  - **Files:** `backend/.env.example` (Modify), `webapp/.env.example` (Modify)
  - **Change:** In `backend/.env.example`, ensure `BROADCAST_CONNECTION=pusher`, add `PUSHER_APP_KEY=`, `PUSHER_APP_SECRET=`, `PUSHER_APP_ID=`, `PUSHER_APP_CLUSTER=mt1`, `REVERB_APP_KEY=`, `REVERB_APP_SECRET=`, `REVERB_APP_ID=`, `REVERB_HOST=127.0.0.1`, `REVERB_PORT=8080`, `REVERB_SCHEME=http`. In `webapp/.env.example`, preserve `VITE_API_BASE_URL` per AC-73 invariant (realtime configuration served via `/api/v1/broadcasting/config`).
  - **Test:** None — documentation/env templates.
  - **Covers:** FR-01, FR-04
  - **Depends on:** None
  - **Done when:** Both `.env.example` files contain valid environment configuration.

- [x] **TASK-03 — Create broadcasting configuration file**
  - **Files:** `backend/config/broadcasting.php` (Create)
  - **Change:** Create configuration returning connections for `'pusher'`, `'reverb'`, `'log'`, and `'null'`, with default set to `env('BROADCAST_CONNECTION', 'pusher')`. Ensure `'pusher'` driver options use TLS, cluster from env, and standard Pusher credentials. Ensure `'reverb'` connection specifies host, port, scheme, and Reverb app credentials.
  - **Test:** `php -l backend/config/broadcasting.php` passes syntax check.
  - **Covers:** FR-01, AC-01, AC-02, AC-03
  - **Depends on:** TASK-01, TASK-02
  - **Done when:** `config('broadcasting.default')` and `config('broadcasting.connections.pusher')` resolve valid configuration arrays.

---

## 5. Phase 2 — Backend

- **Goal:** Register channels routing, secure channel authorization callback, upgrade `MessageSent` to broadcast post-commit, and prove with feature tests.
- **Exit check:** `ConversationChannelAuthorizationTest` and `MessageSentBroadcastTest` both pass.

- [x] **TASK-04 — Register channel authorization route and membership check**
  - **Files:** `backend/routes/channels.php` (Create), `backend/bootstrap/app.php` (Modify), `backend/tests/Feature/Messaging/ConversationChannelAuthorizationTest.php` (Create)
  - **Change:**
    - In `backend/routes/channels.php`, define `Broadcast::channel('conversation.{conversationId}', function (User $user, int $conversationId) { return ConversationMember::where('conversation_id', $conversationId)->where('user_id', $user->id)->exists(); });`.
    - In `backend/bootstrap/app.php`, specify `channels: __DIR__.'/../routes/channels.php'` in `withRouting()`, and configure broadcast auth routes under `/api/v1/broadcasting/auth` guarded by `['auth:sanctum', 'account.active']`.
  - **Test:** `backend/tests/Feature/Messaging/ConversationChannelAuthorizationTest.php` — asserts HTTP 200 for member, HTTP 403 for non-member, HTTP 401 for unauthenticated.
  - **Covers:** FR-02, AC-04, AC-05, AC-06, AC-23
  - **Depends on:** TASK-03
  - **Done when:** Feature test passes asserting channel authorization behavior across member, non-member, and guest callers.

- [x] **TASK-05 — Upgrade MessageSent event to broadcast with explicit payload**
  - **Files:** `backend/app/Events/Messaging/MessageSent.php` (Modify), `backend/tests/Unit/Messaging/MessageSentPayloadTest.php` (Create)
  - **Change:**
    - Implement `Illuminate\Contracts\Broadcasting\ShouldBroadcastNow` on `MessageSent`.
    - Implement `broadcastOn(): array` returning `[new PrivateChannel('conversation.'.$this->message->conversation_id)]`.
    - Implement `broadcastAs(): string` returning `'message.sent'`.
    - Implement `broadcastWith(): array` serializing the message into an explicit `'message'` dictionary matching `DirectMessage` (`id`, `conversation_id`, `sender_id`, `parent_message_id`, `type`, `content`, `metadata`, `edited_at`, `created_at`, `reply_to`, `sender`). Ensure no tokens or internal secrets are serialized.
  - **Test:** `backend/tests/Unit/Messaging/MessageSentPayloadTest.php` — asserts `broadcastWith()` produces exact keys matching `DirectMessage` schema without sensitive attributes.
  - **Covers:** FR-03, AC-08, AC-09, AC-10
  - **Depends on:** TASK-04
  - **Done when:** Unit test passes verifying `broadcastWith()`, `broadcastAs()`, and `broadcastOn()`.

- [x] **TASK-06 — Feature test for post-commit broadcast dispatch**
  - **Files:** `backend/tests/Feature/Messaging/MessageSentBroadcastTest.php` (Create)
  - **Change:** Write feature test creating conversation, sending message via `SendMessageHandler::execute()`, and asserting `MessageSent` broadcast is dispatched on `private-conversation.{id}` with event name `message.sent` and correct payload after commit. Assert that if transaction fails, event is not dispatched.
  - **Test:** `backend/tests/Feature/Messaging/MessageSentBroadcastTest.php`
  - **Covers:** FR-03, AC-07, AC-24
  - **Depends on:** TASK-05
  - **Done when:** Feature test passes verifying broadcast dispatch post-commit.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** Provide client Echo singleton, create `useConversationChannel` hook with deduplication, and integrate with `ChatWindow` and `MessagesView`.
- **Exit check:** Frontend unit tests for Echo and hook pass; `npm run typecheck` passes.

- [x] **TASK-07 — Create singleton Echo client with axios authorizer**
  - **Files:** `webapp/app/echo.ts` (Create), `webapp/app/echo.test.ts` (Create)
  - **Change:**
    - Implement `getEcho()` and `closeEcho()`.
    - Read `VITE_BROADCAST_CONNECTION` (`pusher` or `reverb`).
    - Configure custom `authorizer` that sends `axiosInstance.post('/api/v1/broadcasting/auth', { socket_id, channel_name })` to automatically include credentials, cookies, and CSRF token.
  - **Test:** `webapp/app/echo.test.ts` — tests singleton return, pusher/reverb configuration options, and custom authorizer behavior.
  - **Covers:** FR-04, AC-11, AC-12, AC-13
  - **Depends on:** TASK-01
  - **Done when:** `echo.test.ts` passes; singleton returns configured Echo client.

- [x] **TASK-08 — Implement useConversationChannel React hook**
  - **Files:** `webapp/src/module/messaging/hooks/useConversationChannel.ts` (Create), `webapp/src/module/messaging/hooks/useConversationChannel.test.ts` (Create)
  - **Change:**
    - Hook signature: `useConversationChannel(conversationId: number | null, onMessageReceived: (message: DirectMessage) => void, onReconnect?: () => void)`.
    - Subscribes to `private-conversation.${conversationId}` using `getEcho().private('conversation.' + conversationId)`.
    - Listens for `.message.sent`.
    - Tracks recent message IDs in a ref/set to deduplicate incoming messages.
    - Tracks connection state: `'connected' | 'connecting' | 'reconnecting' | 'disconnected' | 'failed'`.
    - Calls `echo.leave('conversation.' + conversationId)` on unmount or when `conversationId` changes.
    - When connection recovers, calls `onReconnect()`.
  - **Test:** `webapp/src/module/messaging/hooks/useConversationChannel.test.ts` — asserts subscription, incoming message delivery, duplicate suppression, unmount leave, and connection state transitions.
  - **Covers:** FR-05, AC-14, AC-15, AC-16, AC-17
  - **Depends on:** TASK-07
  - **Done when:** Hook unit test passes with 100% assertions green.

- [x] **TASK-09 — Extend ChatWindow to display connection state badge**
  - **Files:** `webapp/src/module/messaging/components/ChatWindow.tsx` (Modify)
  - **Change:**
    - Accept optional `connectionState?: 'connected' | 'connecting' | 'reconnecting' | 'disconnected' | 'failed'` prop.
    - In the header beside participant info, render a subtle indicator dot with tooltip / `aria-label`:
      - Green dot (`bg-emerald-500` / `var(--color-kliq-accent)`) for `connected`.
      - Pulsing amber dot (`bg-amber-500 animate-pulse`) for `connecting` or `reconnecting`.
      - Slate/red dot (`bg-slate-400` / `bg-rose-500`) for `disconnected` or `failed`.
  - **Test:** Update `webapp/src/module/messaging/components/ChatWindow.test.tsx` to assert connection state indicator rendering.
  - **Covers:** FR-07, AC-21, AC-22
  - **Depends on:** TASK-08
  - **Done when:** `ChatWindow.test.tsx` passes asserting connection badge rendering.

- [x] **TASK-10 — Connect useConversationChannel in MessagesView**
  - **Files:** `webapp/src/module/home/components/MessagesView.tsx` (Modify)
  - **Change:**
    - Call `useConversationChannel(selectedConversationId, handleRealtimeMessage, handleReconnect)`.
    - `handleRealtimeMessage(message)`:
      - If `message.conversation_id === selectedConversationId`, append to `messages` state (checking ID to avoid duplicates).
      - Update `conversations` list: find conversation, update `last_message` and `updated_at`, move to index 0 of `conversations`.
    - `handleReconnect()`:
      - Re-fetch latest messages for `selectedConversationId` via `messagingApi.listMessages(selectedConversationId)` to backfill any messages missed while offline.
    - Pass `connectionState` to `ChatWindow`.
  - **Test:** `webapp/src/module/home/components/MessagesView.test.tsx` — verify that existing tests remain green.
  - **Covers:** FR-06, AC-18, AC-19, AC-20
  - **Depends on:** TASK-08, TASK-09
  - **Done when:** `MessagesView.tsx` compiles cleanly with no type errors and existing tests pass.

---

## 7. Phase 4 — Validation

- **Goal:** Verify end-to-end realtime behavior across backend and frontend, ensuring all acceptance criteria are met.
- **Exit check:** All backend and frontend test suites pass with zero failures; `check-changed.mjs` passes.

- [x] **TASK-11 — Frontend realtime integration tests**
  - **Files:** `webapp/src/module/home/components/MessagesView.realtime.test.tsx` (Create)
  - **Change:** Integration test mocking `getEcho()` and channel events: simulate incoming `message.sent` broadcast from another user; verify message appears in `ChatWindow` stream and conversation preview updates in `ConversationList`.
  - **Test:** `npx vitest run src/module/home/components/MessagesView.realtime.test.tsx`
  - **Covers:** AC-18, AC-19, AC-20
  - **Depends on:** TASK-10
  - **Done when:** Realtime integration test passes.

- [x] **TASK-12 — Backend end-to-end realtime lifecycle test**
  - **Files:** `backend/tests/Feature/Messaging/RealtimeDeliveryLifecycleTest.php` (Create)
  - **Change:** Full lifecycle feature test verifying:
    1. Member authenticates and subscribes to channel `/api/v1/broadcasting/auth`.
    2. Member sends message via `POST /api/v1/conversations/{id}/messages`.
    3. Event `MessageSent` is verified to broadcast on `private-conversation.{id}` with wire name `message.sent` and matching payload.
    4. Non-member attempt to authenticate channel returns 403 Forbidden.
  - **Test:** `php artisan test --filter=RealtimeDeliveryLifecycleTest`
  - **Covers:** SC-01, SC-02, SC-03, SC-06, AC-01..AC-24
  - **Depends on:** TASK-06, TASK-11
  - **Done when:** Lifecycle feature test passes completely.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | `php artisan test --filter=test_pusher_configuration` | TASK-03, TASK-12 |
| AC-02 | Automated | `php artisan test --filter=test_reverb_configuration` | TASK-03, TASK-12 |
| AC-03 | Automated | `php artisan test --filter=test_log_broadcaster` | TASK-03, TASK-12 |
| AC-04 | Automated | `php artisan test --filter=test_member_can_authorize_conversation_channel` | TASK-04 |
| AC-05 | Automated | `php artisan test --filter=test_non_member_cannot_authorize_conversation_channel` | TASK-04 |
| AC-06 | Automated | `php artisan test --filter=test_unauthenticated_cannot_authorize_channel` | TASK-04 |
| AC-07 | Automated | `php artisan test --filter=test_message_sent_broadcasts_on_private_conversation_channel` | TASK-05, TASK-06 |
| AC-08 | Automated | `php artisan test --filter=test_message_sent_broadcast_as_message_sent` | TASK-05, TASK-06 |
| AC-09 | Automated | `php artisan test --filter=test_message_sent_payload_matches_direct_message_contract` | TASK-05 |
| AC-10 | Automated | `php artisan test --filter=test_message_sent_payload_excludes_sensitive_attributes` | TASK-05 |
| AC-11 | Automated | `npx vitest run app/echo.test.ts -t "returns singleton"` | TASK-07 |
| AC-12 | Automated | `npx vitest run app/echo.test.ts -t "configures pusher"` | TASK-07 |
| AC-13 | Automated | `npx vitest run app/echo.test.ts -t "configures reverb"` | TASK-07 |
| AC-14 | Automated | `npx vitest run src/module/messaging/hooks/useConversationChannel.test.ts -t "subscribes"` | TASK-08 |
| AC-15 | Automated | `npx vitest run src/module/messaging/hooks/useConversationChannel.test.ts -t "receives message"` | TASK-08 |
| AC-16 | Automated | `npx vitest run src/module/messaging/hooks/useConversationChannel.test.ts -t "ignores duplicate"` | TASK-08 |
| AC-17 | Automated | `npx vitest run src/module/messaging/hooks/useConversationChannel.test.ts -t "leaves channel on unmount"` | TASK-08 |
| AC-18 | Automated | `npx vitest run src/module/home/components/MessagesView.realtime.test.tsx -t "appends message"` | TASK-10, TASK-11 |
| AC-19 | Automated | `npx vitest run src/module/home/components/MessagesView.realtime.test.tsx -t "updates sidebar"` | TASK-10, TASK-11 |
| AC-20 | Automated | `npx vitest run src/module/home/components/MessagesView.realtime.test.tsx -t "deduplicates sender"` | TASK-10, TASK-11 |
| AC-21 | Automated | `npx vitest run src/module/messaging/components/ChatWindow.test.tsx -t "connected indicator"` | TASK-09 |
| AC-22 | Automated | `npx vitest run src/module/messaging/components/ChatWindow.test.tsx -t "reconnecting indicator"` | TASK-09 |
| AC-23 | Automated | `php artisan test --filter=test_malformed_channel_rejected` | TASK-04 |
| AC-24 | Automated | `php artisan test --filter=test_rollback_prevents_broadcast` | TASK-06 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `cd backend && composer require pusher/pusher-php-server` | After TASK-01 | `composer remove pusher/pusher-php-server` |
| 2 | `cd webapp && npm install laravel-echo pusher-js` | After TASK-01 | `npm uninstall laravel-echo pusher-js` |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 2 | 2026-10-30 | 1.0 | Align TASK-02 with AC-73 single-source-of-truth topology (Case 1) | TASK-02 |
| 1 | 2026-10-29 | 1.0 | Created plan | All |

