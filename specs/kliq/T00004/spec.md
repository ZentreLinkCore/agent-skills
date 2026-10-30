# Feature Specification — Realtime Delivery Foundation

<!--
TEMPLATE: feature-specification (used by /webkit-specify)
Ticket: T00004 (kliq)
Feature: Realtime Delivery Foundation
-->

## Metadata

| Field | Value |
| --- | --- |
| Project Name | kliq |
| Ticket Number | T00004 |
| Feature Name | Realtime Delivery Foundation |
| Created Date | 2026-10-29 |
| Specification Version | 1.0 |
| Status | Done |

---

## 1. Overview

- **What is being built:** The core realtime WebSocket infrastructure for Kliq, configuring backend broadcasting via Pusher and Laravel Reverb, authorizing the private conversation channel, broadcasting post-commit `message.sent` events, and integrating a singleton Laravel Echo client in the React webapp with automatic deduplication, connection state indicators, and reconnection synchronization.
- **Problem it solves:** In T00003, messaging operates solely over synchronous HTTP request/response; conversation participants cannot receive incoming messages live and must manually reload or poll to see new messages sent by other members.
- **Why this feature exists:** Realtime message delivery is essential for a fluid, modern messaging experience, enabling instant conversation updates while strictly preserving PostgreSQL as the authoritative single source of truth.

---

## 2. Objective

### Main Goals

1. Establish Laravel 11 broadcasting infrastructure (`backend/config/broadcasting.php`, `backend/bootstrap/app.php`, env configuration, and `pusher/pusher-php-server` dependency) supporting both Pusher (production) and Reverb (local/development).
2. Authorize the private conversation channel `private-conversation.{conversationId}` via `backend/routes/channels.php` at `/api/v1/broadcasting/auth`, guarded by `auth:sanctum` and `account.active`, allowing only active conversation members.
3. Update `backend/app/Events/Messaging/MessageSent.php` to implement `ShouldBroadcastNow`, broadcast on `private-conversation.{conversationId}` with event name `message.sent`, and serialize an explicit, secure payload matching the frontend `DirectMessage` schema without exposing internal metadata or secrets.
4. Establish the webapp's Echo singleton in `webapp/app/echo.ts` using `laravel-echo` and `pusher-js`, bridging channel authorization to `/api/v1/broadcasting/auth` through `axiosInstance` to leverage Sanctum cookie/token authentication.
5. Create the `useConversationChannel` React hook (`webapp/src/module/messaging/hooks/useConversationChannel.ts`) to manage subscription lifecycle, message deduplication by ID, connection states (`connected`, `connecting`, `reconnecting`, `disconnected`, `failed`), and channel cleanup on unmount.
6. Connect `MessagesView.tsx` and `ChatWindow.tsx` so that incoming messages dynamically append to the chat stream, update the sidebar conversation preview and timestamp, and display an unobtrusive connection status indicator.

### Expected Outcome

When User A sends a message in conversation X, User B (viewing conversation X) receives and sees the message instantly without reloading. If User B is browsing their conversation list, the conversation's preview and timestamp update in realtime. Unauthorized users attempting to subscribe to a conversation channel are rejected with HTTP 403 Forbidden. If the WebSocket connection drops, the UI indicates reconnection status and synchronizes missed messages upon reconnect while allowing standard REST API sending to continue uninterrupted.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Channel membership authorization | 100% of non-member subscription attempts to `private-conversation.{id}` rejected | Feature test asserting HTTP 403 Forbidden for non-member broadcast auth request |
| SC-02 | Unauthenticated channel access prevention | 100% of unauthenticated subscription attempts rejected | Feature test asserting HTTP 401 Unauthorized for unauthenticated broadcast auth request |
| SC-03 | Post-commit broadcast guarantee | 0 broadcasts emitted for rolled back database transactions | Feature test verifying event is dispatched strictly after `DB::transaction()` commit |
| SC-04 | Message deduplication | 0 duplicate messages rendered in the UI upon repeated event delivery | Hook unit test asserting duplicate event with identical message ID is ignored |
| SC-05 | Client subscription cleanup | 100% of channels unsubscribed on component unmount or conversation switch | Hook unit test asserting `echo.leave()` is called on unmount |
| SC-06 | Provider independence | Server and client operate transparently on either `pusher` or `reverb` broker | Unit/Feature tests validating broadcast and Echo client configuration against both drivers |

---

## 3. Background and Motivation

- **Current limitation:** T00003 introduced 1:1 direct messaging backed by PostgreSQL, but delivery is purely request/response. When User A sends a message to User B, User B has no way of knowing a message arrived unless they manually refresh the page or trigger an HTTP request.
- **Business or technical reason:** Users expect modern chat platforms to deliver text messages immediately. Polling creates excessive HTTP load and latency, while WebSockets allow instantaneous bidirectional state notifications.
- **Why this solution is needed:** Laravel Broadcasting paired with Laravel Echo is the standard, battle-tested realtime solution for Laravel and React. Following the agent kit's realtime architecture (`.agents/rules/conditional/realtime.md`), the REST API persists the data first and broadcasting only distributes the verified record, ensuring offline durability and zero risk of phantom messages.

---

## 4. Scope

### Included

- **Backend Broadcasting Infrastructure:**
  - `backend/config/broadcasting.php` supporting `pusher` and `reverb` connections, defaulting to `env('BROADCAST_CONNECTION', 'pusher')`.
  - Channel authorization route registration in `backend/bootstrap/app.php` at `/api/v1/broadcasting/auth` protected by `auth:sanctum` and `account.active`.
  - Channel authorization callback in `backend/routes/channels.php` for `conversation.{conversationId}` verifying membership in `conversation_members`.
  - Upgraded `backend/app/Events/Messaging/MessageSent.php` implementing `Illuminate\Contracts\Broadcasting\ShouldBroadcastNow`, broadcasting on `new PrivateChannel('conversation.'.$this->message->conversation_id)` as `message.sent`.
  - Explicit event payload transformer in `MessageSent::broadcastWith()` returning a sanitized `message` dictionary matching `DirectMessage`.
  - Addition of `pusher/pusher-php-server` to `backend/composer.json`.
  - Environment variable declarations in `backend/.env.example`.
- **Frontend Realtime Integration:**
  - Addition of `laravel-echo` and `pusher-js` to `webapp/package.json`.
  - Singleton Echo client in `webapp/app/echo.ts` with `getEcho()` and `closeEcho()`, provider switch via `VITE_BROADCAST_CONNECTION`, and `axiosInstance` authorizer.
  - Subscription hook `webapp/src/module/messaging/hooks/useConversationChannel.ts` supporting channel subscription, message deduplication, connection state tracking, and cleanup.
  - UI integration into `webapp/src/module/messaging/components/ChatWindow.tsx` and `webapp/src/module/home/components/MessagesView.tsx` to handle incoming messages and render connection status.
  - Environment variable declarations in `webapp/.env.example`.
- **Test Coverage:**
  - Backend feature tests for channel authorization (`ConversationChannelAuthorizationTest.php`).
  - Backend feature tests for broadcast dispatch and payload serialization (`MessageSentBroadcastTest.php`).
  - Backend unit tests for payload mapping (`MessageSentPayloadTest.php`).
  - Frontend unit tests for Echo singleton (`webapp/app/echo.test.ts`).
  - Frontend unit tests for `useConversationChannel` (`webapp/src/module/messaging/hooks/useConversationChannel.test.ts`).
  - Frontend integration tests for realtime view updates (`webapp/src/module/home/components/MessagesView.realtime.test.tsx`).

### Not Included

- Typing indicators and user presence channels — deferred to T00009.
- Read receipts and message delivery tracking receipts — deferred to T00010.
- Realtime message edit and delete broadcast events — deferred to T00011.
- Realtime message reaction broadcast events — deferred to T00012.
- Community and guild channel broadcasts — deferred to T00005.
- Jam synchronized listening session broadcasts — deferred to T00034.
- In-app notification user channels (`private-user.{userId}`) — deferred to T00023.
- Push notifications via FCM / WebPush — deferred to T00023.
- Runtime dual-provider failover (Pusher/Reverb broker switch is an explicit environment setting per `.agents/rules/conditional/realtime.md`).

---

## 5. User Flow

### Flow 1 — Receiving a direct message in real time (Recipient Member)

**Entry point:** User B is logged into the web application on `/messages` with conversation X active.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | User B opens conversation X. | The client invokes `useConversationChannel(X)`. Echo sends authorization request to `POST /api/v1/broadcasting/auth` with `socket_id` and channel `private-conversation.X`. | Backend verifies User B is in `conversation_members` for conversation X, returns 200 with auth signature. Web client joins channel. |
| 2 | User A sends a message in conversation X via REST API. | Backend commits message to database, then dispatches `MessageSent`. Selected broker (Pusher or Reverb) broadcasts `message.sent` on `private-conversation.X`. | User B's Echo client receives the event on `private-conversation.X`. |
| 3 | User B observes chat window. | `useConversationChannel` checks message ID against loaded message set; verifies it is not a duplicate; appends message to state. | The new message appears at the bottom of User B's message history immediately. The conversation list updates last message preview and moves conversation X to the top. |

**Failure paths:**
- Step 1, when User B's session cookie/token is expired: `POST /api/v1/broadcasting/auth` returns HTTP 401 Unauthorized → Channel subscription fails; connection state reports `failed`; REST auth redirect or re-login triggered.
- Step 2, when WebSocket broker is temporarily unreachable: Message is successfully saved in database via REST API → User B does not receive broadcast immediately; upon WebSocket reconnection or conversation switch/reload, User B fetches message history via `GET /api/v1/conversations/{id}/messages`.

---

### Flow 2 — Sender message reconciliation (Sender Member)

**Entry point:** User A is sending a message from `ChatWindow.tsx` in conversation X.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | User A types message and clicks Send. | Frontend calls `sendMessage()` REST API and optimistically/locally appends the returned message. | Message is displayed in User A's chat window. |
| 2 | Backend dispatches `MessageSent` on `private-conversation.X`. | Broker broadcasts `message.sent` to all channel subscribers, including User A's socket. | User A's Echo listener receives `message.sent`. |
| 3 | `useConversationChannel` receives event. | Hook checks incoming `event.message.id`. An existing message with that ID already exists in `messages` state. | Hook ignores the duplicate event; no duplicate message is added; UI remains stable. |

---

### Flow 3 — Connection drop and reconnection (Connected Member)

**Entry point:** User B is actively viewing conversation X when client network drops.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Network connection is lost. | Echo / Pusher client detects socket disconnection; updates connection state to `reconnecting` or `disconnected`. | Status indicator in ChatWindow header changes from green to amber/gray ("Connecting..."). |
| 2 | Network connection returns. | Echo automatically reconnects; re-authenticates private channels via `POST /api/v1/broadcasting/auth`; triggers `onReconnect` callback. | Status indicator returns to green ("Connected"). Hook calls catch-up callback which re-fetches latest messages, ensuring no missed messages during downtime. |

---

### Flow 4 — Unauthorized subscription attempt (Non-member)

**Entry point:** Authenticated User C attempts to subscribe to `private-conversation.X` where User C is NOT a member.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Client requests subscription to `private-conversation.X`. | Echo makes `POST /api/v1/broadcasting/auth` with `channel_name: "private-conversation.X"`. | Backend checks `ConversationMember` for User C and conversation X. Record does not exist. |
| 2 | Backend finishes authorization check. | Route returns HTTP 403 Forbidden with `{"message": "This action is unauthorized."}`. | Echo subscription is rejected. User C receives no events for conversation X. |

---

## 6. Functional Requirements

### FR-01 — Backend Broadcasting Configuration & Provider Selection

- **Requirement ID:** FR-01
- **Description:** Provide centralized broadcasting configuration in `backend/config/broadcasting.php` supporting both `pusher` and `reverb` connections, controlled by the `BROADCAST_CONNECTION` environment variable.
- **Expected Behavior:**
  - `BROADCAST_CONNECTION=pusher` configures Pusher server with `PUSHER_APP_KEY`, `PUSHER_APP_SECRET`, `PUSHER_APP_ID`, `PUSHER_APP_CLUSTER`, `useTLS: true`.
  - `BROADCAST_CONNECTION=reverb` configures Reverb server with `REVERB_APP_KEY`, `REVERB_APP_SECRET`, `REVERB_APP_ID`, `REVERB_HOST`, `REVERB_PORT`, `REVERB_SCHEME`.
  - `BROADCAST_CONNECTION=null` or `log` supported for testing and quiet execution.
  - No runtime dual-broadcasting: a single active driver handles event distribution.
- **Verified by:** AC-01, AC-02, AC-03

### FR-02 — Private Conversation Channel Authorization

- **Requirement ID:** FR-02
- **Description:** Secure the private conversation channel `private-conversation.{conversationId}` via `backend/routes/channels.php` at `/api/v1/broadcasting/auth`.
- **Expected Behavior:**
  - Channel name pattern: `conversation.{conversationId}` (Echo automatically prefixes `private-` on the wire).
  - Verification logic: User must be authenticated (`User $user`) and must exist in `conversation_members` where `conversation_id = $conversationId` and `user_id = $user->id`.
  - If member: returns authorization response (HTTP 200 with JSON authorization payload).
  - If non-member: returns HTTP 403 Forbidden.
  - If unauthenticated: returns HTTP 401 Unauthorized.
- **Verified by:** AC-04, AC-05, AC-06

### FR-03 — Post-Commit Message Broadcast (`MessageSent` / `message.sent`)

- **Requirement ID:** FR-03
- **Description:** Update `backend/app/Events/Messaging/MessageSent.php` to broadcast the newly created message to conversation members immediately after database transaction commit.
- **Expected Behavior:**
  - Implements `Illuminate\Contracts\Broadcasting\ShouldBroadcastNow`.
  - `broadcastOn()` returns `[new PrivateChannel('conversation.'.$this->message->conversation_id)]`.
  - `broadcastAs()` returns `'message.sent'`.
  - `broadcastWith()` returns `['message' => $payload]` where `$payload` strictly matches `DirectMessage`:
    - `id` (int)
    - `conversation_id` (int)
    - `sender_id` (int)
    - `parent_message_id` (int|null)
    - `type` (string)
    - `content` (string, sanitized)
    - `metadata` (array|null)
    - `edited_at` (string|null, ISO 8601)
    - `created_at` (string, ISO 8601)
    - `reply_to` (object|null: `id`, `sender_name`, `content`)
    - `sender` (object: `id`, `username`, `display_name`, `avatar_url`)
  - No passwords, tokens, session IDs, or private database columns are included.
- **Verified by:** AC-07, AC-08, AC-09, AC-10

### FR-04 — Client Echo Singleton & Authentication Bridge

- **Requirement ID:** FR-04
- **Description:** Implement `webapp/app/echo.ts` providing a singleton Echo client using `laravel-echo` and `pusher-js`, bridging authentication through `axiosInstance`.
- **Expected Behavior:**
  - `getEcho()` returns the existing Echo instance or initializes one if none exists.
  - `closeEcho()` cleanly disconnects and nullifies the instance.
  - Uses `VITE_BROADCAST_CONNECTION` (`pusher` or `reverb`).
  - Pusher mode uses `VITE_PUSHER_APP_KEY`, `cluster: VITE_PUSHER_APP_CLUSTER`, `forceTLS: true`.
  - Reverb mode uses `VITE_REVERB_APP_KEY`, `wsHost: VITE_REVERB_HOST`, `wsPort: VITE_REVERB_PORT`, `forceTLS: VITE_REVERB_SCHEME === 'https'`, `enabledTransports: ['ws', 'wss']`.
  - `authEndpoint`: `'/api/v1/broadcasting/auth'`.
  - Custom `authorizer` delegating to `axiosInstance.post('/api/v1/broadcasting/auth', { socket_id, channel_name })` to automatically provide cookies/tokens, CSRF tokens, and base URL handling.
- **Verified by:** AC-11, AC-12, AC-13

### FR-05 — Realtime Conversation Subscription Hook & Deduplication

- **Requirement ID:** FR-05
- **Description:** Create `webapp/src/module/messaging/hooks/useConversationChannel.ts` to encapsulate channel lifecycle, event listening, and message deduplication.
- **Expected Behavior:**
  - Subscribes to `private-conversation.${conversationId}` when `conversationId` is valid.
  - Listens for `.message.sent` event.
  - Dispatches message to `onMessageReceived(message)` callback.
  - Tracks existing message IDs to ignore duplicate deliveries (e.g. sender's own echoed message or broker redelivery).
  - Exposes `connectionState`: `'connected' | 'connecting' | 'reconnecting' | 'disconnected' | 'failed'`.
  - Calls `echo.leave('conversation.' + conversationId)` when `conversationId` changes or component unmounts.
  - Provides `onReconnect` callback trigger to re-synchronize latest messages after an offline duration.
- **Verified by:** AC-14, AC-15, AC-16, AC-17

### FR-06 — UI Message Stream & Conversation List Synchronization

- **Requirement ID:** FR-06
- **Description:** Integrate `useConversationChannel` in `MessagesView.tsx` and `ChatWindow.tsx` to display incoming messages live and update sidebar previews.
- **Expected Behavior:**
  - When a message arrives for the active conversation, it is appended to the message list in chronological order.
  - The conversation's entry in the sidebar (`conversations` state) updates its `last_message` preview and `updated_at` timestamp and moves to the top of the conversation list.
  - If the window is scrolled to the bottom, it auto-scrolls to display the new message; if scrolled up, it renders the "Jump to latest" button.
- **Verified by:** AC-18, AC-19, AC-20

### FR-07 — Realtime Connection State Feedback

- **Requirement ID:** FR-07
- **Description:** Render visual feedback for the realtime connection state in `ChatWindow.tsx`.
- **Expected Behavior:**
  - Header displays a subtle connection indicator dot:
    - Green (`bg-emerald-500` / `var(--color-kliq-accent)`): `connected`
    - Amber pulsing (`bg-amber-500 animate-pulse`): `connecting` or `reconnecting`
    - Slate/Red (`bg-slate-400` / `bg-rose-500`): `disconnected` or `failed`
  - Accessible `aria-label` or title reflects the exact state (e.g. "Realtime: Connected").
- **Verified by:** AC-21, AC-22

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Channel authorization enforced on every private channel subscription; payloads exclude credentials/tokens | 100% of unauthorized attempts rejected; 0 sensitive tokens in payloads |
| NFR-02 | Performance | Broadcast event dispatch overhead on message write | < 25ms backend overhead; event payload size < 4 KB |
| NFR-03 | Scalability | Single shared WebSocket connection per client session; no multiple Echo instances | Exactly 1 active WebSocket connection per client browser tab |
| NFR-04 | Maintainability | Adheres to Kliq backend handler and frontend hook architectural patterns | Full compliance with `.agents/rules/conditional/realtime.md` |
| NFR-05 | Reliability | Database commit precedes broadcast; client safely handles duplicates and drops | 0 orphan broadcasts for rolled back transactions; 0 duplicate renders on redelivery |

---

## 8. Technical Design

### Architecture

- **Where it fits:** Backend: `app/Events/Messaging/`, `routes/channels.php`, `config/broadcasting.php`. Frontend: `webapp/app/echo.ts`, `webapp/src/module/messaging/hooks/`.
- **Pattern followed:** Laravel 11 Broadcasting + Laravel Echo React Hook with post-commit event dispatching (`.agents/rules/conditional/realtime.md`).

| Component | Status | Path |
| --- | --- | --- |
| Broadcasting Config | New | `backend/config/broadcasting.php` |
| Channel Routes | New | `backend/routes/channels.php` |
| Broadcast Auth Routing | Extended | `backend/bootstrap/app.php` |
| MessageSent Event | Extended | `backend/app/Events/Messaging/MessageSent.php` |
| SendMessageHandler | Reused | `backend/app/Handlers/Messaging/SendMessageHandler.php` |
| Echo Singleton | New | `webapp/app/echo.ts` |
| useConversationChannel Hook | New | `webapp/src/module/messaging/hooks/useConversationChannel.ts` |
| ChatWindow Component | Extended | `webapp/src/module/messaging/components/ChatWindow.tsx` |
| MessagesView Component | Extended | `webapp/src/module/home/components/MessagesView.tsx` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `echo.ts` | `webapp/app/echo.ts` | New | Echo client singleton with axios authorizer |
| `useConversationChannel` | `webapp/src/module/messaging/hooks/useConversationChannel.ts` | New | Channel subscription, deduplication, connection state |
| `ChatWindow` | `webapp/src/module/messaging/components/ChatWindow.tsx` | Extended | Displays connection state badge and auto-scrolls on new message |
| `MessagesView` | `webapp/src/module/home/components/MessagesView.tsx` | Extended | Connects `useConversationChannel` to update message stream and sidebar |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `connectionState` | `useConversationChannel.ts` | `'connected' \| 'connecting' \| 'reconnecting' \| 'disconnected' \| 'failed'` | Pusher/Echo connection state change event |
| `messages` | `MessagesView.tsx` | `DirectMessage[]` | Incoming `message.sent` event appended (if not duplicate) |
| `conversations` | `MessagesView.tsx` | `ConversationSummary[]` | Incoming `message.sent` updates `last_message` and reorders list |

**API / WebSocket interaction**

| Trigger | Endpoint / Channel | Event | On Success | On Error |
| --- | --- | --- | --- | --- |
| Conversation selected | `POST /api/v1/broadcasting/auth` | Channel auth | Subscribes to `private-conversation.{id}` | Status set to `failed`; error logged |
| Channel subscribed | `private-conversation.{id}` | `.message.sent` | Deduplicates and appends message to list | N/A |
| Reconnection event | Broker reconnect | Connect | Triggers `onReconnect` message catch-up | Retries connection |

### Backend

**Endpoints / Routes**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| POST | `/api/v1/broadcasting/auth` | `broadcasting.auth` | Laravel Broadcast Controller | Authenticated users (`auth:sanctum`, `account.active`) |

**Channel Definition (`backend/routes/channels.php`)**

```php
use App\Models\ConversationMember;
use App\Models\User;
use Illuminate\Support\Facades\Broadcast;

Broadcast::channel('conversation.{conversationId}', function (User $user, int $conversationId) {
    return ConversationMember::where('conversation_id', $conversationId)
        ->where('user_id', $user->id)
        ->exists();
});
```

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `MessageSent` | `backend/app/Events/Messaging/MessageSent.php` | Extended | Implements `ShouldBroadcastNow`, defines channel, event name, and payload |
| `SendMessageHandler` | `backend/app/Handlers/Messaging/SendMessageHandler.php` | Reused | Calls `MessageSent::dispatch($message)` after transaction commit |

**Broadcast Event Contract — `private-conversation.{conversationId}` → `message.sent`**

```jsonc
{
  "message": {
    "id": 105,
    "conversation_id": 12,
    "sender_id": 4,
    "parent_message_id": null,
    "type": "text",
    "content": "Hey there! How is the project going?",
    "metadata": null,
    "edited_at": null,
    "created_at": "2026-10-29T14:32:00.000000Z",
    "reply_to": null,
    "sender": {
      "id": 4,
      "username": "alex",
      "display_name": "Alex River",
      "avatar_url": "/storage/avatars/alex.png"
    }
  }
}
```

### Database

**Tables**

All tables were created in T00003 and are reused read-only for realtime delivery. No database migrations or schema alterations are required.

| Table | Status | Purpose |
| --- | --- | --- |
| `conversations` | Reused | Conversation root records |
| `conversation_members` | Reused | Pivot table queried by channel authorization callback |
| `messages` | Reused | Messages table containing persisted message records |

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| Pusher Channels | Production WebSocket broker | Pusher HTTP API & Pusher JS SDK | App Key & App Secret HMAC | Default 5s timeout | Log warning; client falls back to REST re-fetch |
| Laravel Reverb | Development/Local WebSocket broker | Pusher protocol compatible WebSockets | Reverb Key & Reverb Secret | Default 5s timeout | Log warning; client falls back to REST re-fetch |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | `BROADCAST_CONNECTION=pusher` set in `.env` | Backend resolves broadcast manager | Default connection is `pusher` with Pusher driver options configured |
| AC-02 | FR-01 | `BROADCAST_CONNECTION=reverb` set in `.env` | Backend resolves broadcast manager | Default connection is `reverb` with Reverb driver options configured |
| AC-03 | FR-01 | `BROADCAST_CONNECTION=log` set in `.env` | `MessageSent` is dispatched | Event broadcast details logged without external broker connection |
| AC-04 | FR-02 | User A is a member of conversation 10 | User A requests `POST /api/v1/broadcasting/auth` with `channel_name: "private-conversation.10"` | Returns HTTP 200 with JSON authorization signature |
| AC-05 | FR-02 | User B is NOT a member of conversation 10 | User B requests `POST /api/v1/broadcasting/auth` with `channel_name: "private-conversation.10"` | Returns HTTP 403 Forbidden with `{"message": "This action is unauthorized."}` |
| AC-06 | FR-02 | Unauthenticated request | Caller requests `POST /api/v1/broadcasting/auth` without token/session | Returns HTTP 401 Unauthorized |
| AC-07 | FR-03 | Message 101 created in conversation 10 | `MessageSent` event is inspected | Implements `ShouldBroadcastNow`, broadcasts on `private-conversation.10` |
| AC-08 | FR-03 | `MessageSent` event | `broadcastAs()` is evaluated | Returns exactly `'message.sent'` |
| AC-09 | FR-03 | `MessageSent` event with sender and profile | `broadcastWith()` is evaluated | Returns dictionary with key `'message'` containing full `DirectMessage` fields matching AC-10 |
| AC-10 | FR-03 | `MessageSent` payload | Payload serialized | Excludes passwords, tokens, remember tokens, and internal database credentials |
| AC-11 | FR-04 | Webapp running in browser | `getEcho()` is called | Returns single shared Echo instance; subsequent calls return identical instance |
| AC-12 | FR-04 | Webapp with `VITE_BROADCAST_CONNECTION=pusher` | Echo client initialized | Broadcaster set to `pusher`, configured with cluster and key |
| AC-13 | FR-04 | Webapp with `VITE_BROADCAST_CONNECTION=reverb` | Echo client initialized | Broadcaster set to `reverb`, configured with wsHost and wsPort |
| AC-14 | FR-05 | User views conversation 10 | `useConversationChannel(10, onMessage)` mounts | Subscribes to `private-conversation.10` and listens for `.message.sent` |
| AC-15 | FR-05 | Hook subscribed to conversation 10 | Incoming `.message.sent` event with ID 200 arrives | Calls `onMessage` with received `DirectMessage` object |
| AC-16 | FR-05 | Hook already received message ID 200 | Second `.message.sent` event with ID 200 arrives | Second event is ignored; `onMessage` not called duplicate times |
| AC-17 | FR-05 | Active conversation changes from 10 to 11 or unmounts | Hook cleanup runs | Leaves channel `conversation.10` via `echo.leave()` |
| AC-18 | FR-06 | User B viewing conversation 10 | Realtime message arrives from User A | Message appends to active chat stream; chat window scrolls to bottom |
| AC-19 | FR-06 | User viewing conversation list | Realtime message arrives for conversation 10 | Conversation 10's preview text, timestamp, and position in list update live |
| AC-20 | FR-06 | User A sends message via REST API | REST call succeeds and broadcast event arrives | Chat window displays message once without duplication |
| AC-21 | FR-07 | WebSocket connection is active | `useConversationChannel` monitors state | `connectionState` is `'connected'`; header renders green dot |
| AC-22 | FR-07 | Network disconnects | WebSocket drops | `connectionState` transitions to `'reconnecting'`; header renders amber indicator |
| AC-23 | NFR-01 | Malformed channel name requested (e.g. `private-conversation.abc`) | Caller requests authorization | Returns HTTP 403 or 404 without server exception |
| AC-24 | NFR-05 | Database transaction fails on message send | Transaction rolls back | `MessageSent` is NOT dispatched; no broadcast occurs |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | Channel name missing or invalid ID format (e.g. `private-conversation.-1`) | Returns 403 Forbidden | AC-23 |
| EC-02 | Empty data | Conversation has no messages yet when realtime message arrives | Message renders as the first message; empty state disappears | AC-18 |
| EC-03 | Permission | User is removed from conversation while channel is open | Next authorization request or reconnect rejects with 403 | AC-05 |
| EC-04 | Failure | Realtime broker is down or unreachable | Client indicates `disconnected`/`failed`; REST sending continues working; re-fetches on reconnect | AC-22 |
| EC-05 | Unexpected behavior | Broker redelivers identical message event | Hook deduplication filters message by `message.id`; no duplicate render | AC-16 |
| EC-06 | Unexpected behavior | Message received for a conversation other than the active one | Active chat window ignores message; sidebar preview updates | AC-19 |
| EC-07 | Failure | Rapid conversation switching | Previous channels cleanly unsubscribed; race conditions prevented | AC-17 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `MessageSent::broadcastWith` | Returns explicit payload matching `DirectMessage`; hides sensitive fields | AC-09, AC-10 |
| `MessageSent::broadcastOn` | Returns `PrivateChannel('conversation.'.$id)` | AC-07 |
| `MessageSent::broadcastAs` | Returns `'message.sent'` | AC-08 |
| `echo.ts` | Initializes singleton Echo instance with correct config and custom authorizer | AC-11, AC-12, AC-13 |
| `useConversationChannel` | Subscribes, receives event, filters duplicates, leaves on unmount, handles connection states | AC-14, AC-15, AC-16, AC-17, AC-21, AC-22 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `POST /api/v1/broadcasting/auth` (member) | Authenticated user in conversation | 200 OK with authorization signature | AC-04 |
| `POST /api/v1/broadcasting/auth` (non-member) | Authenticated user NOT in conversation | 403 Forbidden | AC-05 |
| `POST /api/v1/broadcasting/auth` (guest) | No authentication cookie/token | 401 Unauthorized | AC-06 |
| `SendMessageHandler::execute` | Database transaction commit | `Event::assertDispatched(MessageSent::class)` post-commit | AC-07, AC-24 |
| `MessagesView` Realtime | Mock Echo channel firing `message.sent` | Updates chat stream and conversation preview | AC-18, AC-19, AC-20 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Two browser sessions: User A and User B | 1. Both open conversation X. 2. User A sends message. | User B sees message appear immediately without refreshing. | AC-18 |
| MT-02 | User B on conversation list view | User A sends message in conversation X. | Conversation X moves to top of User B's list with new preview text. | AC-19 |
| MT-03 | User viewing conversation X | Turn off network in DevTools; wait 3s; turn on network. | Indicator turns amber ("Reconnecting"), then green ("Connected"); messages sync. | AC-21, AC-22 |

**Test command:**
- Backend: `php artisan test --filter=Messaging`
- Frontend: `npm test -- --run`

---

## 13. Security Considerations

### Authentication

- Broadcasting channel authorization route `/api/v1/broadcasting/auth` requires authentication via `auth:sanctum` and `account.active`.
- Unauthenticated requests are rejected with HTTP 401 Unauthorized.
- Suspended or inactive user accounts are rejected with HTTP 403 Forbidden via `account.active` middleware.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Conversation Member | Subscribe to `private-conversation.{conversationId}` | N/A |
| Non-Member User | None (blocked from conversation channel) | 403 Forbidden `{"message": "This action is unauthorized."}` |
| Guest / Unauthenticated | None | 401 Unauthorized `{"message": "Unauthenticated."}` |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `socket_id` | Required, string, valid socket format | 422 Unprocessable Entity / 403 |
| `channel_name` | Required, string, format `private-conversation.{id}` | 403 Forbidden |

### Data Protection

- **Sensitive fields:** Passwords, API tokens, session IDs, internal server secrets, and private metadata are never broadcast.
- **Exposure rules:** `broadcastWith()` explicitly filters and transforms data to match the public `DirectMessage` schema.
- **Write protection:** Broadcasting is read-only for clients; clients cannot publish directly to server channels. All messages must enter via the validated, sanitized `POST /api/v1/conversations/{id}/messages` endpoint.

### API Security

- **Object access (IDOR):** Checked strictly via `ConversationMember::where('conversation_id', $conversationId)->where('user_id', $user->id)->exists()`.
- **Mass assignment:** N/A (broadcasting is an outbound event notification).
- **Rate limits:** Channel auth is throttled under standard API rate limiting (`throttle:60,1`).

---

## 14. Implementation Notes

- **Conventions to follow:** Thin channel callbacks in `routes/channels.php`; `.agents/rules/conditional/realtime.md`; single shared Echo instance in `webapp/app/echo.ts`.
- **Do not change:**
  - `POST /api/v1/conversations/{conversation}/messages` endpoint path or controller signature.
  - Existing database tables (`conversations`, `conversation_members`, `messages`).
  - `ApiResponse.php` envelope structure.
- **Known pitfalls:**
  - Event name prefixing: Laravel Echo expects event names to start with a dot (`.listen('.message.sent', ...)`) when `broadcastAs()` is used, otherwise Echo prepends the namespace.
  - Channel name prefixing: Laravel Echo automatically prepends `private-` when subscribing via `echo.private('conversation.' + id)`. In `routes/channels.php`, the channel is declared without `private-` (`conversation.{conversationId}`).
  - Post-commit dispatch: `MessageSent` must be dispatched after `DB::transaction()` commits (already established in `SendMessageHandler.php`).
- **Config / environment:**
  - Backend: `BROADCAST_CONNECTION`, `PUSHER_APP_KEY`, `PUSHER_APP_SECRET`, `PUSHER_APP_ID`, `PUSHER_APP_CLUSTER`, `REVERB_APP_KEY`, `REVERB_APP_SECRET`, `REVERB_APP_ID`, `REVERB_HOST`, `REVERB_PORT`, `REVERB_SCHEME`.
  - Frontend: `VITE_API_BASE_URL` (only key in `webapp/.env.example` per AC-73 topology); broadcast settings resolved dynamically from backend endpoint `GET /api/v1/broadcasting/config` with local fallback. Vite dev server proxies `/api` to backend.
- **Deployment / rollback:**
  - Deploy: Install `pusher/pusher-php-server` and `npm install` for `laravel-echo` & `pusher-js`. Configure environment keys.
  - Rollback: Revert `BROADCAST_CONNECTION=null` or `log`; clients continue operating via standard REST requests.
- **Review findings:** code-review v1 #1 — WebSocket connection must disconnect on user logout (closeEcho() on logout / unauthorized) -> fixed 2026-10-30; code-review v1 #2 — attachment preview object URLs must be revoked on submit -> fixed 2026-10-30.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | The Kliq webapp uses Pusher for production and Reverb for local development | If another broker is chosen, configuration keys change | Confirmed in SRS `System Architecture/4.32` and `context.md` |
| A-02 | Channel authorization should be mounted under `/api/v1/broadcasting/auth` with Sanctum middleware | If default `/broadcasting/auth` is used, web middleware differences could complicate token auth | Confirmed in Project Gate & API specification |
| A-03 | Direct messages are the sole domain entity requiring realtime distribution in T00004 | If typing or presence were required now, scope would expand | Confirmed by ROADMAP.md and context.md §1 |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Environment-selected broker (Pusher or Reverb) via `BROADCAST_CONNECTION` without client runtime auto-failover | Client runtime dual-broker auto-failover | Runtime failover causes double-delivery bugs and conflicts with `.agents/rules/conditional/realtime.md` |
| D-02 | Broadcast auth route mounted at `/api/v1/broadcasting/auth` using `['auth:sanctum', 'account.active']` | Default `/broadcasting/auth` with web session guard only | Sanctum unified endpoint supports both SPA session cookies and Bearer tokens for mobile/tests |
| D-03 | Wire event name `'message.sent'` with explicit `DirectMessage` shaped payload | Flat payload or full Eloquent model dump | Matches SRS §7.12 and frontend `DirectMessage` interface; prevents security leaks of internal columns |
| D-04 | Message deduplication by `message.id` inside `useConversationChannel` | Polling reconciliation | Instant client-side deduplication prevents duplicate rendering of sender's own message |
| D-05 | Deferring `private-user.{userId}` channel to T00023 | Creating user channel in T00004 | T00004 focus is direct conversation realtime delivery foundation; user notifications belong to T00023 |

### Open Questions

None. All technical choices are resolved through existing codebase conventions, SRS specifications, and agent kit rules.

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-10-30 | Minor | Review findings recorded — /webkit-fix T00004 --code-review (run v1): #1–#2 | Applied fixes for socket lifecycle on logout and object URL revocation on submit | §14 |
| 1.0 | 2026-10-30 | Minor | Clarify frontend realtime config resolution via /api/v1/broadcasting/config preserving AC-73 invariant | Spec error found by verify run v1 (Case 1) | §14 |
| 1.0 | 2026-10-29 | Initial | Created specification | Base specification for Realtime Delivery Foundation | All |

