# Feature Specification — Direct Messaging Basics (1:1, text only, request/response)

<!--
TEMPLATE: feature-specification (used by /webkit-specify)
Ticket: T00003 (kliq)
Feature: Direct Messaging Basics (1:1, text only, request/response)
-->

## Metadata

| Field | Value |
| --- | --- |
| Project Name | kliq |
| Ticket Number | T00003 |
| Feature Name | Direct Messaging Basics (1:1, text only, request/response) |
| Created Date | 2026-10-29 |
| Specification Version | 1.1 |
| Status | Done |

---

## 1. Overview

- **What is being built:** A complete 1:1 direct messaging foundation enabling authenticated users to initiate or reopen private direct conversations with other members, send text messages, load paginated message history, and interact through a responsive web interface.
- **Problem it solves:** Authenticated users currently have user accounts (T00001) and presentation profiles (T00002) but have no capability to communicate privately with other members, and the webapp's Messages view relies on static mock data.
- **Why this feature exists:** Direct messaging is the core communication pillar of the Kliq platform; members need private, reliable, server-authorized text conversations backed by PostgreSQL as the authoritative source of truth before real-time delivery (T00004) and communities (T00005) are built.

---

## 2. Objective

### Main Goals

1. Provide database schema and models for `conversations`, `conversation_members`, and `messages` with soft deletion, referential integrity, and composite indexes.
2. Implement versioned REST API endpoints under `/api/v1/conversations` for starting/retrieving direct conversations, listing conversations, reading cursor-paginated message history, and sending text messages.
3. Enforce server-side membership authorization on all conversation interactions, rejecting non-members with HTTP 403 Forbidden.
4. Guarantee idempotency when opening direct conversations: selecting an existing 1:1 conversation between two users returns the existing record rather than creating duplicates.
5. Support an optional `Idempotency-Key` header on message submission to prevent duplicate message creation during network retries.
6. Connect the webapp interface (`webapp/src/module/messaging/` integrated into `MessagesView.tsx` and `PublicProfileModal.tsx`) to real backend endpoints.

### Expected Outcome

An authenticated user can find another registered user, initiate a direct conversation, see that conversation appear in their conversation list, send sanitized text messages, view chronological message history with pagination, and reload the application with all conversation data intact. Non-members cannot inspect or submit messages to conversations they do not belong to.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Direct conversation idempotency | 100% of duplicate create requests return existing conversation | Automated feature test asserting exactly 1 conversation record exists for any 2 users |
| SC-02 | Membership isolation | 100% of non-member access attempts rejected | Automated feature test asserting 403 Forbidden with `FORBIDDEN` error code |
| SC-03 | Message history query performance | < 50ms database execution time | Query execution plan utilizing composite index `(conversation_id, id)` |
| SC-04 | Message content safety | 0 unescaped/stored script tags | Automated unit and feature tests asserting HTML stripping via `strip_tags()` |
| SC-05 | Webapp functional integration | Full chat lifecycle operational | Vitest component tests and manual walkthrough (MT-01 through MT-06) |

---

## 3. Background and Motivation

- **Current limitation:** `webapp/src/module/home/components/MessagesView.tsx` renders static mock chat messages in memory. There are no backend database tables, models, queries, handlers, or routes for conversations or messages.
- **Business or technical reason:** Kliq SRS §3.3 specifies private and group messaging as a primary capability. SRS §4.13 and §4.30 mandate that PostgreSQL is the authoritative system of record for all message persistence prior to real-time broadcast.
- **Why this solution is needed:** Building synchronous request/response direct messaging first isolates data modeling, validation, sanitization, and authorization from real-time WebSocket connection handling. T00004 builds on top of this verified foundation to add push notifications and broadcast events.

---

## 4. Scope

### Included

- **Database schema migrations:**
  - `conversations` table (`id`, `type`, `title`, `created_by`, `created_at`, `updated_at`, `deleted_at`).
  - `conversation_members` table (`id`, `conversation_id`, `user_id`, `role`, `joined_at`, `left_at`, `created_at`, `updated_at`, unique constraint on `[conversation_id, user_id]`).
  - `messages` table (`id`, `conversation_id`, `channel_id`, `sender_id`, `parent_message_id`, `type`, `content`, `metadata`, `edited_at`, `created_at`, `updated_at`, `deleted_at`, composite index on `[conversation_id, id]`).
- **Eloquent Models:** `Conversation`, `ConversationMember`, `Message` with relationships and cast definitions.
- **Backend API Endpoints (`/api/v1`):**
  - `POST /api/v1/conversations` (Start or retrieve direct conversation).
  - `GET /api/v1/conversations` (List authenticated user's conversations with other participant profile and last message preview).
  - `GET /api/v1/conversations/{conversation}` (Get single conversation details and participants).
  - `GET /api/v1/conversations/{conversation}/messages` (List messages with cursor pagination and participant profiles).
  - `POST /api/v1/conversations/{conversation}/messages` (Send text message with optional `Idempotency-Key` header).
- **Backend Architecture:** FormRequests for payload validation, Queries for reads, Handlers for transactional writes, dispatch of `MessageSent` application event after commit.
- **Webapp Integration:**
  - TypeScript types and API client in `webapp/src/module/messaging/`.
  - Conversation list and message stream components integrated into `MessagesView.tsx`.
  - "Message" button on `PublicProfileModal.tsx` that initiates or opens a direct conversation and navigates to it.
- **Direct Message Interaction Suite:**
  - Message reactions (`POST /api/v1/conversations/{conversation}/messages/{message}/reactions`) with user toggle, reaction badges, and portal emoji picker.
  - Inline message editing (`PUT /api/v1/conversations/{conversation}/messages/{message}`) preserving reply context with `(edited)` tag.
  - Soft deletion (`DELETE /api/v1/conversations/{conversation}/messages/{message}`) for author or admin.
  - Quoted message replies (`parent_message_id`) with parent preview banner and in-stream quote.
  - Message forwarding modal to target conversations with copy-text helper.
  - Attachment button with categorized file insertion.
  - Auto-scroll lock with near-bottom detection and "Jump to latest" floating pill button.

### Not Included

- Realtime WebSocket / Echo broadcasting (deferred to T00004).
- Community channels and guild text channels (deferred to T00005).
- Group conversations with multiple members and member administration (deferred to T00015 / T00016).
- Binary cloud file storage / S3 bucket uploads (deferred to T00018).
- Typing indicators and presence tracking (deferred to T00009).
- Read receipts and delivery receipts (deferred to T00010).
- Push and in-app notifications (deferred to T00023).

---

## 5. User Flow

### Flow 1 — Start or Open a Direct Conversation (Member)

**Entry point:** "Message" button in `PublicProfileModal.tsx` or `POST /api/v1/conversations`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | User clicks "Message" on another member's profile modal. | Client sends `POST /api/v1/conversations` with `{ "type": "direct", "user_ids": [<recipient_id>] }`. | Request initiated with Sanctum cookie session. |
| 2 | Backend validates input and verifies recipient exists, is active, and is not the caller. | Backend queries for an existing direct conversation between the two users. | Existing conversation located, or a new conversation with 2 member rows is created in a database transaction. |
| 3 | Backend responds with conversation details. | Client receives HTTP 200 (if existed) or HTTP 201 (if created) with conversation details and other participant's profile. | Modal closes, webapp switches view to `messages`, and the conversation is actively selected in the thread. |

**Failure paths:**
- Step 2, when `recipient_id` equals authenticated user: Backend returns HTTP 422 with `error_code: "VALIDATION_ERROR"` and message `Cannot start a direct conversation with yourself.`
- Step 2, when `recipient_id` does not exist or is inactive/suspended: Backend returns HTTP 422 with `error_code: "VALIDATION_ERROR"` and message `The selected recipient is invalid or inactive.`
- Step 2, when `type` is not `direct`: Backend returns HTTP 422 with `error_code: "VALIDATION_ERROR"`.

---

### Flow 2 — List Authenticated User's Conversations (Member)

**Entry point:** Navigating to Messages tab (`HomeNav = 'messages'`) or `GET /api/v1/conversations`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | User opens the Messages view in the webapp. | Client dispatches `GET /api/v1/conversations`. | Request executed with session credentials. |
| 2 | Backend filters conversations where the authenticated user is an active member. | Backend eager-loads other members' profiles and the latest message for each conversation. | Returns HTTP 200 with list of conversation objects ordered by latest message `created_at` descending (or conversation `created_at` if no messages). |
| 3 | Client renders conversation list in the left pane. | Displays other participant's display name, avatar, status indicator, and preview snippet of latest message. | If list is empty, renders friendly empty state: "No conversations yet. Start a conversation by visiting a member's profile." |

**Failure paths:**
- Step 1, when unauthenticated: Backend returns HTTP 401 with `error_code: "UNAUTHENTICATED"`. Client redirects to `/login`.

---

### Flow 3 — Read Conversation Message History (Member)

**Entry point:** Selecting a conversation from the conversation list or `GET /api/v1/conversations/{conversation}/messages`

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | User clicks on a conversation from the sidebar list. | Client dispatches `GET /api/v1/conversations/{conversation}/messages?limit=50`. | Request executed. |
| 2 | Backend verifies caller membership in `{conversation}`. | Backend queries `messages` table for `{conversation}`, applying cursor pagination ordered chronologically. | Returns HTTP 200 with `messages` array and pagination `meta` (`next_cursor`, `prev_cursor`, `per_page`). |
| 3 | Client renders messages in chronological order in the chat stream. | Messages display sender name, avatar, formatted timestamp, and message text. | Chat stream automatically scrolls to the most recent message at the bottom. |
| 4 | User scrolls up to view older history. | Client dispatches `GET /api/v1/conversations/{conversation}/messages?cursor=<next_cursor>&limit=50`. | Older messages prepended to chat stream preserving scroll position. |

**Failure paths:**
- Step 2, when user is not a member of the conversation: Backend returns HTTP 403 Forbidden with `error_code: "FORBIDDEN"` and message `This action is unauthorized.`
- Step 2, when conversation does not exist or is soft-deleted: Backend returns HTTP 404 Not Found with `error_code: "NOT_FOUND"`.

---

### Flow 4 — Send a Text Message (Member)

**Entry point:** Typing into chat input and submitting (Enter or Send button)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | User types message text and presses Enter or clicks Send. | Client disables submit button, generates client-side UUID for `Idempotency-Key`, and posts to `/api/v1/conversations/{conversation}/messages`. | Payload `{ "type": "text", "content": "..." }` with header `Idempotency-Key: <uuid>` dispatched. |
| 2 | Backend checks rate limit (`throttle:30,1`) and verifies caller membership. | Validates content (`string`, `min: 1`, `max: 5000`), sanitizes HTML tags via `strip_tags()`, and checks cache for existing idempotency key. | If cached response exists, returns cached HTTP 201 response. Otherwise, writes message in a transaction. |
| 3 | Backend persists message to PostgreSQL. | Transaction commits, stores response in cache for 24h under the idempotency key, dispatches `MessageSent` event. | Returns HTTP 201 Created with persisted message object (`id`, `conversation_id`, `sender_id`, `content`, `created_at`, sender profile). |
| 4 | Client receives response. | Appends new message to the chat stream, clears input box, re-enables submit button, and scrolls to bottom. | Conversation in sidebar list updates its last message preview and moves to top of list. |

**Failure paths:**
- Step 2, when content is whitespace only or exceeds 5000 characters: Backend returns HTTP 422 with `error_code: "VALIDATION_ERROR"`.
- Step 2, when user exceeds 30 messages in 1 minute: Backend returns HTTP 429 Too Many Requests with `error_code: "TOO_MANY_REQUESTS"`.
- Step 2, when user is not a member: Backend returns HTTP 403 Forbidden with `error_code: "FORBIDDEN"`.

---

## 6. Functional Requirements

### FR-01 — Direct Conversation Creation and Idempotency
- **Requirement ID:** FR-01
- **Description:** Authenticated users shall be able to initiate a 1:1 direct conversation by specifying `type: "direct"` and a single recipient user ID. If an active direct conversation already exists between the two users, the system shall return the existing conversation record rather than creating a duplicate.
- **Expected Behavior:**
  - Endpoint: `POST /api/v1/conversations`.
  - Body: `{ "type": "direct", "user_ids": [ <number> ] }`.
  - When no prior conversation exists: creates `conversations` record (`type = 'direct'`, `created_by = auth->id`) and two `conversation_members` records (`role = 'member'`) inside a database transaction. Returns HTTP 201 with conversation payload.
  - When conversation already exists: returns HTTP 200 with the existing conversation payload and its members.
  - Rejects self-conversation (`user_ids` containing auth user id) with HTTP 422.
  - Rejects inactive, suspended, or non-existent recipient user IDs with HTTP 422.
- **Verified by:** AC-01, AC-02, AC-03, AC-04, AC-05.

### FR-02 — Conversation Details Retrieval
- **Requirement ID:** FR-02
- **Description:** An authenticated participant shall be able to fetch the details of a specific conversation, including participant profiles.
- **Expected Behavior:**
  - Endpoint: `GET /api/v1/conversations/{conversation}`.
  - Returns conversation `id`, `type`, `title`, `created_at`, and an array of `members` with user ID, username, display name, and avatar URL.
  - Returns HTTP 403 Forbidden if the caller is not an active member.
  - Returns HTTP 404 Not Found if the conversation does not exist or is soft-deleted.
- **Verified by:** AC-06, AC-07, AC-08.

### FR-03 — Authenticated User Conversation Listing
- **Requirement ID:** FR-03
- **Description:** An authenticated user shall be able to retrieve a list of all active conversations in which they are a participant, including the other participant's profile and the most recent message preview.
- **Expected Behavior:**
  - Endpoint: `GET /api/v1/conversations`.
  - Supports query parameters: `per_page` (default 20, max 50).
  - Orders conversations by the timestamp of their latest message descending (or conversation `created_at` if no messages exist).
  - For each direct conversation, includes `other_user` object containing `id`, `username`, `display_name`, `avatar_url`, and `status_message`.
  - Includes `last_message` object containing `id`, `sender_id`, `content`, `type`, and `created_at` (or `null` if empty).
- **Verified by:** AC-09, AC-10, AC-11.

### FR-04 — Cursor-Paginated Message History Retrieval
- **Requirement ID:** FR-04
- **Description:** An authenticated member shall be able to retrieve messages for a conversation ordered chronologically, using cursor-based pagination.
- **Expected Behavior:**
  - Endpoint: `GET /api/v1/conversations/{conversation}/messages`.
  - Parameters: `limit` (default 50, min 1, max 100), `cursor` (string, base64 encoded cursor).
  - Returns `{ "messages": [ ... ], "meta": { "per_page": 50, "next_cursor": "...", "prev_cursor": "..." } }`.
  - Each message item includes `id`, `conversation_id`, `sender_id`, `type`, `content`, `metadata`, `created_at`, and `sender` object (`id`, `username`, `display_name`, `avatar_url`).
  - Requires active conversation membership; returns HTTP 403 Forbidden otherwise.
- **Verified by:** AC-12, AC-13, AC-14, AC-15.

### FR-05 — Send Direct Text Message
- **Requirement ID:** FR-05
- **Description:** An authenticated member shall be able to send a text message to a conversation.
- **Expected Behavior:**
  - Endpoint: `POST /api/v1/conversations/{conversation}/messages`.
  - Payload: `{ "type": "text", "content": "Hello world!" }`.
  - Validates `type` is `"text"` and `content` is a non-empty string of length 1 to 5000 characters.
  - Sanitizes `content` via `strip_tags()` to eliminate dangerous markup.
  - Associates `sender_id` with authenticated user and stores in PostgreSQL `messages` table.
  - Dispatches `App\Events\Messaging\MessageSent` application event after database transaction commit.
  - Returns HTTP 201 Created with message payload.
  - Requires active conversation membership; returns HTTP 403 Forbidden otherwise.
- **Verified by:** AC-16, AC-17, AC-18, AC-19, AC-20.

### FR-06 — Optional Message Idempotency
- **Requirement ID:** FR-06
- **Description:** The message submission endpoint shall accept an optional `Idempotency-Key` HTTP header.
- **Expected Behavior:**
  - Header: `Idempotency-Key: <string up to 64 chars>`.
  - If header is provided, the backend caches the JSON response keyed by `idempotency:msg:{user_id}:{key}` for 24 hours.
  - Subsequent requests with the same key from the same user within 24 hours return the cached response without creating duplicate database rows.
  - If header is absent, normal message insertion proceeds.
- **Verified by:** AC-21, AC-22.

### FR-07 — Strict Server-Side Access Authorization
- **Requirement ID:** FR-07
- **Description:** Access to conversation metadata, conversation history, and message creation must be authorized strictly on the backend.
- **Expected Behavior:**
  - A user who is not a member of `{conversation}` receives HTTP 403 Forbidden for `GET /api/v1/conversations/{conversation}`, `GET /api/v1/conversations/{conversation}/messages`, and `POST /api/v1/conversations/{conversation}/messages`.
  - The response body conforms to `ApiResponse::error(..., 403, 'FORBIDDEN', 'This action is unauthorized.')`.
- **Verified by:** AC-07, AC-14, AC-19.

### FR-08 — Webapp Direct Messaging Interface
- **Requirement ID:** FR-08
- **Description:** The web client shall integrate direct messaging capabilities into the Home app shell.
- **Expected Behavior:**
  - Replaces mock data in `MessagesView.tsx` with live data fetched via `messaging.api.ts`.
  - Displays conversation list in the sidebar with active conversation selection, avatars, and latest message snippet.
  - Renders message stream with sender avatars, names, relative timestamps, and bubble styling adhering to Kliq design tokens.
  - Provides message composer with auto-clearing input, disabled state while sending, and keyboard submission (Enter sends, Shift+Enter for newline if multi-line).
  - Adds a "Message" button to `PublicProfileModal.tsx` that calls `createOrGetDirectConversation(userId)` and switches navigation to the conversation.
- **Verified by:** AC-23, AC-24, AC-25, AC-26, AC-27.

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Server-side authorization and input sanitization | 100% membership enforcement; HTML stripped from message content; zero IDOR vulnerabilities |
| NFR-02 | Performance | Message listing and sending response times | p95 < 80ms response time on PostgreSQL indexed queries with 50,000 messages |
| NFR-03 | Scalability | Database indexing and cursor pagination | `(conversation_id, id)` composite index prevents full table scans on history load |
| NFR-04 | Maintainability | Strict compliance with Kliq backend architecture | Thin controller calling static `Query::execute()` and `Handler::execute()`; standard FormRequests; no controller `try/catch` |
| NFR-05 | Reliability | Transactional writes and duplicate suppression | Atomic multi-table conversation creation; idempotency cache guard; zero orphaned records |

---

## 8. Technical Design

### Architecture

- **Where it fits:** Backend `app/Http/Controllers/Messaging/`, `app/Queries/Messaging/`, `app/Handlers/Messaging/`, `app/Http/Requests/Messaging/`, `app/Models/`. Frontend `webapp/src/module/messaging/` and integration in `webapp/src/module/home/components/MessagesView.tsx`.
- **Pattern followed:** Kliq Thin Controller + Static Query/Handler pattern (reference: `app/Http/Controllers/Profile/ProfileController.php`, `app/Queries/Profile/GetProfileQuery.php`, `app/Handlers/Profile/UpdateProfileHandler.php`).

| Component | Status | Path |
| --- | --- | --- |
| `Conversation` Model | New | `backend/app/Models/Conversation.php` |
| `ConversationMember` Model | New | `backend/app/Models/ConversationMember.php` |
| `Message` Model | New | `backend/app/Models/Message.php` |
| `User` Model | Extended | `backend/app/Models/User.php` (add `conversations()` and `messages()` relations) |
| `CreateConversationRequest` | New | `backend/app/Http/Requests/Messaging/CreateConversationRequest.php` |
| `SendMessageRequest` | New | `backend/app/Http/Requests/Messaging/SendMessageRequest.php` |
| `GetConversationsQuery` | New | `backend/app/Queries/Messaging/GetConversationsQuery.php` |
| `GetConversationDetailQuery` | New | `backend/app/Queries/Messaging/GetConversationDetailQuery.php` |
| `GetMessagesQuery` | New | `backend/app/Queries/Messaging/GetMessagesQuery.php` |
| `CreateOrGetDirectConversationHandler` | New | `backend/app/Handlers/Messaging/CreateOrGetDirectConversationHandler.php` |
| `SendMessageHandler` | New | `backend/app/Handlers/Messaging/SendMessageHandler.php` |
| `ConversationController` | New | `backend/app/Http/Controllers/Messaging/ConversationController.php` |
| `MessageController` | New | `backend/app/Http/Controllers/Messaging/MessageController.php` |
| `MessageSent` Event | New | `backend/app/Events/Messaging/MessageSent.php` |
| `messaging.php` routes | New | `backend/routes/api/messaging.php` |
| `api.php` routes orchestrator | Extended | `backend/routes/api.php` (mount messaging routes) |
| `messaging.api.ts` | New | `webapp/src/module/messaging/api/messaging.api.ts` |
| `types.ts` | New | `webapp/src/module/messaging/types.ts` |
| `ConversationList.tsx` | New | `webapp/src/module/messaging/components/ConversationList.tsx` |
| `ChatWindow.tsx` | New | `webapp/src/module/messaging/components/ChatWindow.tsx` |
| `MessagesView.tsx` | Extended | `webapp/src/module/home/components/MessagesView.tsx` |
| `PublicProfileModal.tsx` | Extended | `webapp/src/module/profile/components/PublicProfileModal.tsx` |
| `HomePage.tsx` | Extended | `webapp/src/module/home/pages/HomePage.tsx` |

---

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `ConversationList` | `webapp/src/module/messaging/components/ConversationList.tsx` | New | Renders sidebar list of 1:1 conversations, user avatars, online presence mock/stub, unread badge, and selection handling. |
| `ChatWindow` | `webapp/src/module/messaging/components/ChatWindow.tsx` | New | Renders active conversation header, scrollable message feed, sender avatars, formatted timestamps, message input composer, and submit button. |
| `MessagesView` | `webapp/src/module/home/components/MessagesView.tsx` | Extended | Integrates `ConversationList` and `ChatWindow`, manages active conversation state and initial loading. |
| `PublicProfileModal` | `webapp/src/module/profile/components/PublicProfileModal.tsx` | Extended | Adds "Message" button that triggers conversation creation/lookup and switches view to the conversation. |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `conversations` | `MessagesView` local state | `ConversationSummary[]` | Loaded on mount; updated when new conversation created or message sent |
| `selectedConversationId` | `MessagesView` / `HomePage` state | `number \| null` | User selects conversation in list or clicks "Message" in profile modal |
| `messages` | `ChatWindow` local state | `DirectMessage[]` | Loaded on conversation change; appended on message send |
| `hasMoreMessages` | `ChatWindow` local state | `boolean` | Updated from cursor pagination `next_cursor` |
| `nextCursor` | `ChatWindow` local state | `string \| null` | Updated from API `meta.next_cursor` |
| `isSending` | `ChatWindow` local state | `boolean` | Set true on send click, false on API resolution |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Mount `MessagesView` | `GET /api/v1/conversations` | Skeleton in conversation list | Set conversations list; select first conversation if available | Render error alert in sidebar |
| Click conversation | `GET /api/v1/conversations/{id}/messages` | Skeleton in chat feed | Populate `messages` array, scroll to bottom | Render error alert in chat window |
| Scroll top of feed | `GET /api/v1/conversations/{id}/messages?cursor=...` | Top spinner indicator | Prepend messages to feed preserving scroll position | Display error toast/alert |
| Submit message | `POST /api/v1/conversations/{id}/messages` | Input disabled, send spinner | Append message, clear input, scroll bottom, update sidebar last message | Re-enable input, show error message |
| Click "Message" in profile | `POST /api/v1/conversations` | Modal button spinner | Close modal, switch to Messages view, select conversation | Show error banner in modal |

---

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| `POST` | `/api/v1/conversations` | `v1.conversations.store` | `ConversationController@store` | Authenticated (`auth:sanctum`, `account.active`) |
| `GET` | `/api/v1/conversations` | `v1.conversations.index` | `ConversationController@index` | Authenticated (`auth:sanctum`, `account.active`) |
| `GET` | `/api/v1/conversations/{conversation}` | `v1.conversations.show` | `ConversationController@show` | Authenticated, Member only |
| `GET` | `/api/v1/conversations/{conversation}/messages` | `v1.conversations.messages.index` | `MessageController@index` | Authenticated, Member only |
| `POST` | `/api/v1/conversations/{conversation}/messages` | `v1.conversations.messages.store` | `MessageController@store` | Authenticated, Member only (`throttle:30,1`) |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `ConversationController` | `backend/app/Http/Controllers/Messaging/ConversationController.php` | New | Dispatches conversation index, store, and show to Queries/Handlers. |
| `MessageController` | `backend/app/Http/Controllers/Messaging/MessageController.php` | New | Dispatches message index and store to Queries/Handlers. |
| `CreateConversationRequest` | `backend/app/Http/Requests/Messaging/CreateConversationRequest.php` | New | Validates `type` ('direct'), `user_ids` (array with 1 integer, not self, active user). |
| `SendMessageRequest` | `backend/app/Http/Requests/Messaging/SendMessageRequest.php` | New | Validates `type` ('text'), `content` (required, string, 1-5000 chars). |
| `GetConversationsQuery` | `backend/app/Queries/Messaging/GetConversationsQuery.php` | New | Fetches user's conversations with other member profile and last message. |
| `GetConversationDetailQuery` | `backend/app/Queries/Messaging/GetConversationDetailQuery.php` | New | Verifies membership, returns conversation attributes and member list. |
| `GetMessagesQuery` | `backend/app/Queries/Messaging/GetMessagesQuery.php` | New | Verifies membership, executes cursor pagination with sender eager loading. |
| `CreateOrGetDirectConversationHandler` | `backend/app/Handlers/Messaging/CreateOrGetDirectConversationHandler.php` | New | Finds existing 1:1 conversation or atomically creates conversation + 2 members. |
| `SendMessageHandler` | `backend/app/Handlers/Messaging/SendMessageHandler.php` | New | Verifies membership, sanitizes text, handles idempotency, stores message, dispatches event. |
| `MessageSent` | `backend/app/Events/Messaging/MessageSent.php` | New | Dispatched after message commit for future realtime broadcasting in T00004. |

---

### Request / Response Contracts

#### 1. Start or Retrieve Direct Conversation — `POST /api/v1/conversations`

```jsonc
// Request
{
  "type": "direct",
  "user_ids": [2]
}
```

```jsonc
// 200 OK (Existing conversation found) / 201 Created (New conversation)
{
  "success": true,
  "message": "Conversation retrieved successfully.", // or "Conversation created successfully."
  "data": {
    "id": 1,
    "type": "direct",
    "title": null,
    "created_by": 1,
    "created_at": "2026-10-29T10:00:00.000000Z",
    "other_user": {
      "id": 2,
      "username": "bob",
      "display_name": "Bob Smith",
      "avatar_url": "/storage/avatars/bob.png",
      "status_message": "Working remotely"
    },
    "members": [
      {
        "id": 1,
        "username": "alice",
        "display_name": "Alice",
        "avatar_url": null,
        "role": "member"
      },
      {
        "id": 2,
        "username": "bob",
        "display_name": "Bob Smith",
        "avatar_url": "/storage/avatars/bob.png",
        "role": "member"
      }
    ]
  }
}
```

```jsonc
// 422 Unprocessable Entity
{
  "success": false,
  "message": "Validation failed.",
  "error_code": "VALIDATION_ERROR",
  "errors": {
    "user_ids": [
      "Cannot start a direct conversation with yourself."
    ]
  },
  "request_id": "req_01jban9717..."
}
```

---

#### 2. List Conversations — `GET /api/v1/conversations`

```jsonc
// Request Query Params: ?per_page=20

// 200 OK
{
  "success": true,
  "message": "Operation completed successfully.",
  "data": {
    "conversations": [
      {
        "id": 1,
        "type": "direct",
        "title": null,
        "updated_at": "2026-10-29T10:05:00.000000Z",
        "other_user": {
          "id": 2,
          "username": "bob",
          "display_name": "Bob Smith",
          "avatar_url": "/storage/avatars/bob.png",
          "status_message": "Working remotely"
        },
        "last_message": {
          "id": 105,
          "sender_id": 2,
          "type": "text",
          "content": "Sounds good, see you then!",
          "created_at": "2026-10-29T10:05:00.000000Z"
        }
      }
    ],
    "meta": {
      "total": 1,
      "per_page": 20
    }
  }
}
```

---

#### 3. Get Conversation Details — `GET /api/v1/conversations/{conversation}`

```jsonc
// 200 OK
{
  "success": true,
  "message": "Operation completed successfully.",
  "data": {
    "id": 1,
    "type": "direct",
    "title": null,
    "created_by": 1,
    "created_at": "2026-10-29T10:00:00.000000Z",
    "other_user": {
      "id": 2,
      "username": "bob",
      "display_name": "Bob Smith",
      "avatar_url": "/storage/avatars/bob.png",
      "status_message": "Working remotely"
    },
    "members": [
      {
        "id": 1,
        "username": "alice",
        "display_name": "Alice",
        "avatar_url": null,
        "role": "member"
      },
      {
        "id": 2,
        "username": "bob",
        "display_name": "Bob Smith",
        "avatar_url": "/storage/avatars/bob.png",
        "role": "member"
      }
    ]
  }
}
```

```jsonc
// 403 Forbidden
{
  "success": false,
  "message": "This action is unauthorized.",
  "error_code": "FORBIDDEN",
  "request_id": "req_01jban9718..."
}
```

---

#### 4. List Messages — `GET /api/v1/conversations/{conversation}/messages`

```jsonc
// Request Query Params: ?limit=50&cursor=eyJpZCI6MTAxfQ==

// 200 OK
{
  "success": true,
  "message": "Operation completed successfully.",
  "data": {
    "messages": [
      {
        "id": 101,
        "conversation_id": 1,
        "sender_id": 1,
        "type": "text",
        "content": "Hey Bob, do you have a minute?",
        "metadata": null,
        "created_at": "2026-10-29T10:01:00.000000Z",
        "sender": {
          "id": 1,
          "username": "alice",
          "display_name": "Alice",
          "avatar_url": null
        }
      },
      {
        "id": 102,
        "conversation_id": 1,
        "sender_id": 2,
        "type": "text",
        "content": "Sure, what's up?",
        "metadata": null,
        "created_at": "2026-10-29T10:02:00.000000Z",
        "sender": {
          "id": 2,
          "username": "bob",
          "display_name": "Bob Smith",
          "avatar_url": "/storage/avatars/bob.png"
        }
      }
    ],
    "meta": {
      "per_page": 50,
      "next_cursor": "eyJpZCI6MTAyfQ==",
      "prev_cursor": null
    }
  }
}
```

---

#### 5. Send Text Message — `POST /api/v1/conversations/{conversation}/messages`

```jsonc
// Request
// Headers: Idempotency-Key: 9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d (optional)
{
  "type": "text",
  "content": "Let's review the proposal at 2 PM."
}
```

```jsonc
// 201 Created
{
  "success": true,
  "message": "Message sent successfully.",
  "data": {
    "id": 103,
    "conversation_id": 1,
    "sender_id": 1,
    "type": "text",
    "content": "Let's review the proposal at 2 PM.",
    "metadata": null,
    "created_at": "2026-10-29T10:03:00.000000Z",
    "sender": {
      "id": 1,
      "username": "alice",
      "display_name": "Alice",
      "avatar_url": null
    }
  }
}
```

```jsonc
// 422 Unprocessable Entity
{
  "success": false,
  "message": "Validation failed.",
  "error_code": "VALIDATION_ERROR",
  "errors": {
    "content": [
      "The content field is required."
    ]
  },
  "request_id": "req_01jban9719..."
}
```

---

### Database

#### Tables

| Table | Status | Purpose |
| --- | --- | --- |
| `conversations` | New | Stores direct and group conversation headers, creator reference, and lifecycle timestamps. |
| `conversation_members` | New | Pivot table storing many-to-many membership between users and conversations, with roles and join dates. |
| `messages` | New | Authoritative storage for message records, sender, conversation reference, content, and metadata. |

#### Fields

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| `conversations.id` | `bigint` | No | Auto increment | Primary key | New |
| `conversations.type` | `varchar(20)` | No | `'direct'` | Index | Values: `'direct'`, `'group'` |
| `conversations.title` | `varchar(255)` | Yes | `null` | None | Group title; null for direct |
| `conversations.created_by` | `bigint` | No | None | FK -> `users(id)` cascade | Creator of conversation |
| `conversations.created_at` | `timestamp` | Yes | `null` | None | Laravel standard |
| `conversations.updated_at` | `timestamp` | Yes | `null` | None | Laravel standard |
| `conversations.deleted_at` | `timestamp` | Yes | `null` | Index | SoftDeletes |
| `conversation_members.id` | `bigint` | No | Auto increment | Primary key | New |
| `conversation_members.conversation_id` | `bigint` | No | None | FK -> `conversations(id)` cascade | Foreign key |
| `conversation_members.user_id` | `bigint` | No | None | FK -> `users(id)` cascade | Foreign key |
| `conversation_members.role` | `varchar(20)` | No | `'member'` | None | `'member'`, `'admin'`, `'owner'` |
| `conversation_members.joined_at` | `timestamp` | No | Current timestamp | None | Date joined |
| `conversation_members.left_at` | `timestamp` | Yes | `null` | None | Nullable leave date |
| `conversation_members.created_at` | `timestamp` | Yes | `null` | None | Laravel standard |
| `conversation_members.updated_at` | `timestamp` | Yes | `null` | None | Laravel standard |
| Constraint | `UNIQUE` | No | None | `(conversation_id, user_id)` | Prevents duplicate memberships |
| `messages.id` | `bigint` | No | Auto increment | Primary key | New |
| `messages.conversation_id` | `bigint` | No | None | FK -> `conversations(id)` cascade | Foreign key |
| `messages.channel_id` | `bigint` | Yes | `null` | Index | Reserved for T00005 channels |
| `messages.sender_id` | `bigint` | No | None | FK -> `users(id)` cascade | Foreign key |
| `messages.parent_message_id` | `bigint` | Yes | `null` | FK -> `messages(id)` set null | Reserved for T00013 threads |
| `messages.type` | `varchar(20)` | No | `'text'` | None | Values: `'text'`, etc. |
| `messages.content` | `text` | No | None | None | Sanitized text message body |
| `messages.metadata` | `jsonb` | Yes | `null` | None | Structured payload / future rich content |
| `messages.edited_at` | `timestamp` | Yes | `null` | None | Reserved for T00011 edit |
| `messages.created_at` | `timestamp` | Yes | `null` | Index | Message timestamp |
| `messages.updated_at` | `timestamp` | Yes | `null` | None | Laravel standard |
| `messages.deleted_at` | `timestamp` | Yes | `null` | Index | SoftDeletes |
| Composite Index | Index | No | None | `(conversation_id, id)` | Fast chronological history retrieval |

#### Relationships

- `User` 1–N `ConversationMember` via `conversation_members.user_id`.
- `User` N–M `Conversation` via `conversation_members`.
- `Conversation` 1–N `ConversationMember` via `conversation_members.conversation_id`.
- `Conversation` 1–N `Message` via `messages.conversation_id`.
- `User` 1–N `Message` via `messages.sender_id`.

#### Migrations

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| `2026_10_29_110000_create_conversations_table.php` | Creates `conversations` table with soft deletes | `Schema::dropIfExists('conversations');` |
| `2026_10_29_110100_create_conversation_members_table.php` | Creates `conversation_members` table with unique constraint on `(conversation_id, user_id)` | `Schema::dropIfExists('conversation_members');` |
| `2026_10_29_110200_create_messages_table.php` | Creates `messages` table with composite index on `(conversation_id, id)` | `Schema::dropIfExists('messages');` |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | Authenticated User 1 and User 2 exist with no previous direct conversation | User 1 calls `POST /api/v1/conversations` with `{ "type": "direct", "user_ids": [2] }` | Returns HTTP 201 Created with conversation data; database has 1 row in `conversations` and 2 rows in `conversation_members`. |
| AC-02 | FR-01 | A direct conversation already exists between User 1 and User 2 | User 1 calls `POST /api/v1/conversations` with `{ "type": "direct", "user_ids": [2] }` | Returns HTTP 200 OK with the existing conversation data; no new row is created in `conversations`. |
| AC-03 | FR-01 | A direct conversation already exists between User 1 and User 2 | User 2 calls `POST /api/v1/conversations` with `{ "type": "direct", "user_ids": [1] }` | Returns HTTP 200 OK with the same conversation ID; no duplicate conversation is created. |
| AC-04 | FR-01 | Authenticated User 1 | User 1 calls `POST /api/v1/conversations` with `{ "type": "direct", "user_ids": [1] }` | Returns HTTP 422 Unprocessable Entity with `VALIDATION_ERROR` indicating self-conversations are prohibited. |
| AC-05 | FR-01 | Authenticated User 1 | User 1 calls `POST /api/v1/conversations` with `{ "type": "direct", "user_ids": [99999] }` (non-existent user) | Returns HTTP 422 Unprocessable Entity with `VALIDATION_ERROR`. |
| AC-06 | FR-02 | User 1 is a member of conversation 10 | User 1 calls `GET /api/v1/conversations/10` | Returns HTTP 200 OK with conversation detail and members list. |
| AC-07 | FR-02, FR-07 | User 3 is NOT a member of conversation 10 | User 3 calls `GET /api/v1/conversations/10` | Returns HTTP 403 Forbidden with `error_code: "FORBIDDEN"`. |
| AC-08 | FR-02 | Authenticated user | User calls `GET /api/v1/conversations/9999` (non-existent) | Returns HTTP 404 Not Found with `error_code: "NOT_FOUND"`. |
| AC-09 | FR-03 | User 1 belongs to two conversations with messages | User 1 calls `GET /api/v1/conversations` | Returns HTTP 200 OK with list of 2 conversations ordered by latest message timestamp descending. |
| AC-10 | FR-03 | User 1 has no conversations | User 1 calls `GET /api/v1/conversations` | Returns HTTP 200 OK with `data: { "conversations": [], "meta": { "total": 0, "per_page": 20 } }`. |
| AC-11 | FR-03 | User 1 calls `GET /api/v1/conversations` | Each direct conversation in `data.conversations` | Includes `other_user` object containing `id`, `username`, `display_name`, and `avatar_url`. |
| AC-12 | FR-04 | Conversation 10 has 100 messages and User 1 is a member | User 1 calls `GET /api/v1/conversations/10/messages?limit=50` | Returns HTTP 200 OK with first 50 messages chronologically and a non-null `meta.next_cursor`. |
| AC-13 | FR-04 | User 1 holds `next_cursor` from previous call | User 1 calls `GET /api/v1/conversations/10/messages?cursor=<next_cursor>&limit=50` | Returns HTTP 200 OK with the next 50 messages. |
| AC-14 | FR-04, FR-07 | User 3 is NOT a member of conversation 10 | User 3 calls `GET /api/v1/conversations/10/messages` | Returns HTTP 403 Forbidden with `error_code: "FORBIDDEN"`. |
| AC-15 | FR-04 | Conversation 10 has no messages | Member User 1 calls `GET /api/v1/conversations/10/messages` | Returns HTTP 200 OK with `data.messages` as empty array `[]` and `meta.next_cursor` as `null`. |
| AC-16 | FR-05 | User 1 is a member of conversation 10 | User 1 calls `POST /api/v1/conversations/10/messages` with `{ "type": "text", "content": "Hello!" }` | Returns HTTP 201 Created with message record (`sender_id = 1`, `type = "text"`, `content = "Hello!"`). |
| AC-17 | FR-05 | User 1 submits message with HTML tags `<script>alert(1)</script><b>hi</b>` | Request completes | Stored message content is stripped of HTML tags (`alert(1)hi`); response returns sanitized content. |
| AC-18 | FR-05 | User 1 submits message with empty content or whitespace only | Request completes | Returns HTTP 422 Unprocessable Entity with `VALIDATION_ERROR`. |
| AC-19 | FR-05, FR-07 | User 3 is NOT a member of conversation 10 | User 3 calls `POST /api/v1/conversations/10/messages` with valid content | Returns HTTP 403 Forbidden with `error_code: "FORBIDDEN"`. |
| AC-20 | FR-05 | User 1 sends message exceeding 5000 characters | Request completes | Returns HTTP 422 Unprocessable Entity with `VALIDATION_ERROR`. |
| AC-21 | FR-06 | User 1 sends message with `Idempotency-Key: test-uuid-1` | Request succeeds with HTTP 201 Created | Message record is saved with ID `N`. |
| AC-22 | FR-06 | User 1 repeats identical request with same `Idempotency-Key: test-uuid-1` within 24h | Second request executed | Returns HTTP 201 Created with identical response payload; database still has only 1 message row with ID `N`. |
| AC-23 | FR-08 | User visits webapp Messages view with conversations | Page loads | Conversation list renders with other member avatars, names, and preview snippets. |
| AC-24 | FR-08 | User selects a conversation | Chat window opens | Messages history loads chronologically and scrolls to bottom. |
| AC-25 | FR-08 | User types text into input and presses Enter | Message is sent | Input clears, message immediately appears at bottom of chat stream, conversation list updates preview. |
| AC-26 | FR-08 | User sends empty or whitespace message in web UI | Send button clicked or Enter pressed | Send button is disabled or input remains unsubmitted with no API request fired. |
| AC-27 | FR-08 | User views member profile in `PublicProfileModal` | User clicks "Message" button | Modal initiates direct conversation, navigates to Messages tab, and selects the conversation. |
| AC-28 | NFR-01 | Unauthenticated user | Accesses any `/api/v1/conversations*` route | Returns HTTP 401 Unauthorized with `error_code: "UNAUTHENTICATED"`. |
| AC-29 | NFR-02 | Database execution with 50,000 messages | Querying `GET /api/v1/conversations/{id}/messages` | Query uses composite index `(conversation_id, id)` without sequence scanning entire table. |
| AC-30 | NFR-05 | Inactive or suspended user account | Attempts to send message or start conversation | Rejected with HTTP 403 Forbidden via `account.active` middleware. |
| AC-31 | EC-05 | Concurrent calls to create direct conversation between same two users | Both requests arrive simultaneously | Transaction lock / unique handling ensures only 1 conversation is created, both return valid conversation. |
| AC-32 | FR-05 | Message sent successfully | Database commit completes | `MessageSent` application event is dispatched with message model. |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | `user_ids` missing, empty array, or containing more than 1 user for direct type | Rejected with HTTP 422 `VALIDATION_ERROR`. | AC-04 |
| EC-02 | Invalid input | `content` empty, only spaces, or greater than 5000 characters | Rejected with HTTP 422 `VALIDATION_ERROR`. | AC-18, AC-20 |
| EC-03 | Empty data | User has zero conversations | Returns HTTP 200 with empty array `data.conversations: []`; webapp shows empty state. | AC-10 |
| EC-04 | Empty data | Conversation exists but contains zero messages | Returns HTTP 200 with empty array `data.messages: []`; webapp shows conversation welcome message. | AC-15 |
| EC-05 | Permission | Non-member requests conversation metadata, history, or posts message | Rejected with HTTP 403 Forbidden with `error_code: "FORBIDDEN"`. | AC-07, AC-14, AC-19 |
| EC-06 | Permission | Unauthenticated request to any conversation endpoint | Rejected with HTTP 401 Unauthorized with `error_code: "UNAUTHENTICATED"`. | AC-28 |
| EC-07 | Failure | Non-existent conversation ID in URL path | Returns HTTP 404 Not Found with `error_code: "NOT_FOUND"`. | AC-08 |
| EC-08 | Unexpected behavior | Client retries failed network request with same `Idempotency-Key` header | Cache returns original stored response without creating duplicate message. | AC-22 |
| EC-09 | Unexpected behavior | Both users simultaneously click "Message" on each other's profile | Database transaction locks and returns the single shared direct conversation without duplicate. | AC-31 |
| EC-10 | Security | Message content contains `<script>`, `<iframe>`, or HTML tags | Sanitized with `strip_tags()` before database persistence. | AC-17 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `Conversation` model | Relationships (`members()`, `messages()`, `createdBy()`), attributes, soft deletes | AC-01, AC-02 |
| `ConversationMember` model | Relationships (`conversation()`, `user()`), role cast, unique constraint | AC-01, AC-07 |
| `Message` model | Relationships (`conversation()`, `sender()`), casts, soft deletes | AC-16, AC-17 |
| `SendMessageHandler` | XSS tag stripping, membership check, idempotency caching | AC-16, AC-17, AC-21, AC-22 |
| `CreateOrGetDirectConversationHandler` | Find existing vs create new, transaction rollback on failure | AC-01, AC-02, AC-03 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `POST /api/v1/conversations` | 2 users; direct request | HTTP 201; 1 conversation, 2 members created; returns conversation envelope | AC-01 |
| `POST /api/v1/conversations` (Idempotent) | Existing conversation | HTTP 200; returns existing ID; no duplicate rows | AC-02, AC-03 |
| `POST /api/v1/conversations` (Self) | User tries self ID | HTTP 422 with `VALIDATION_ERROR` | AC-04 |
| `GET /api/v1/conversations` | User with 2 conversations | HTTP 200; conversations ordered by latest message; other participant profile included | AC-09, AC-11 |
| `GET /api/v1/conversations/{id}` | Member vs Non-member | Member gets 200; Non-member gets 403 Forbidden | AC-06, AC-07 |
| `GET /api/v1/conversations/{id}/messages` | Member vs Non-member | Member gets 200 with cursor pagination; Non-member gets 403 | AC-12, AC-13, AC-14 |
| `POST /api/v1/conversations/{id}/messages` | Valid text message | HTTP 201; message persisted in DB; event dispatched | AC-16, AC-32 |
| `POST /api/v1/conversations/{id}/messages` | HTML tags in content | HTTP 201; stored text has tags stripped | AC-17 |
| `POST /api/v1/conversations/{id}/messages` | `Idempotency-Key` header | First call 201; duplicate call returns identical 201 with single DB row | AC-21, AC-22 |
| `POST /api/v1/conversations/{id}/messages` | Rate limiter | 31st message within 1 minute returns HTTP 429 Too Many Requests | AC-16, NFR-02 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Two registered users Alice and Bob | Alice logs in, searches/views Bob's profile, and clicks "Message" | Direct conversation opens with Bob in `MessagesView` | AC-01, AC-27 |
| MT-02 | Conversation open between Alice and Bob | Alice types "Hey Bob!" and hits Enter | Message appears immediately in stream with Alice's avatar and timestamp | AC-25 |
| MT-03 | Message sent | Check conversation list on the left | Bob's conversation displays "Hey Bob!" preview and moves to top | AC-23, AC-25 |
| MT-04 | Alice logs out; Bob logs in | Bob opens Messages view | Bob sees conversation with Alice and the "Hey Bob!" message | AC-09, AC-12 |
| MT-05 | Bob in conversation | Bob replies "Hey Alice, received!" and presses Send | Message appears in Bob's thread and is stored in DB | AC-16, AC-25 |
| MT-06 | Non-member Charlie | Charlie attempts to request Bob and Alice's conversation ID via API | Charlie receives 403 Forbidden | AC-07, AC-14 |

**Test commands:**
- Backend: `php artisan test --filter=Messaging`
- Frontend: `npm run test -- src/module/messaging`

---

## 13. Security Considerations

### Authentication

- All conversation and message endpoints require authentication via Sanctum session cookie or bearer token (`auth:sanctum`).
- Account must be in active status (`account.active` middleware).
- Unauthenticated requests receive HTTP 401 Unauthorized with `error_code: "UNAUTHENTICATED"`.

### Authorization

| Role / Actor | Allowed Actions | Denied Response |
| --- | --- | --- |
| Conversation Member | View conversation, read message history, send text message | N/A |
| Non-Member Authenticated User | Cannot view conversation details, cannot read messages, cannot send messages | HTTP 403 Forbidden (`FORBIDDEN`) |
| Unauthenticated Guest | None | HTTP 401 Unauthorized (`UNAUTHENTICATED`) |
| Inactive / Suspended User | None | HTTP 403 Forbidden (`ACCOUNT_INACTIVE` / `ACCOUNT_SUSPENDED`) |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `type` (conversation) | `required`, `string`, `in:direct` | 422 `VALIDATION_ERROR` |
| `user_ids` (conversation) | `required`, `array`, `size:1`, `exists:users,id` | 422 `VALIDATION_ERROR` |
| `user_ids.*` | Must not equal authenticated user ID; must be active user | 422 `VALIDATION_ERROR` |
| `type` (message) | `required`, `string`, `in:text` | 422 `VALIDATION_ERROR` |
| `content` (message) | `required`, `string`, `min:1`, `max:5000` | 422 `VALIDATION_ERROR` |
| `limit` (paging) | `nullable`, `integer`, `min:1`, `max:100` | 422 `VALIDATION_ERROR` |

### Data Protection

- **Sensitive fields:** Password, emails, and roles of other participants are never included in message responses; only public presentation profile (`id`, `username`, `display_name`, `avatar_url`, `status_message`) is exposed.
- **Exposure rules:** Error messages never expose SQL queries, stack traces, or internal database IDs.
- **Write protection:** Eloquent models use explicit `$fillable` arrays. No mass assignment of `created_by` or `sender_id`.

### API Security

- **Object access (IDOR):** Every access to `/api/v1/conversations/{conversation}/*` verifies that `conversation_members` contains a record matching the conversation ID and authenticated user ID before querying or persisting data.
- **Mass assignment:** `Conversation`, `ConversationMember`, and `Message` models declare strict `$fillable` properties; user IDs are explicitly derived from `$request->user()->id`.
- **Rate limits:** Message creation is throttled at 30 requests per minute per user (`throttle:30,1`) to prevent automated spam floods.

---

## 14. Implementation Notes

- **Conventions to follow:**
  - Kliq backend thin controllers: `app/Http/Controllers/Messaging/`.
  - Static query execution: `App\Queries\Messaging\<QueryName>::execute()`.
  - Static handler execution: `App\Handlers\Messaging\<HandlerName>::execute()`.
  - Database migrations with foreign key constraints and cascade rules.
  - Webapp UI using Tailwind CSS tokens (`bg-kliq-base`, `text-kliq-text`, `border-kliq-border`, etc.).
- **Do not change:**
  - `backend/app/Http/Responses/ApiResponse.php` baseline structure.
  - `backend/app/Models/User.php` existing authentication methods.
  - `backend/app/Http/Controllers/Auth/` or `backend/app/Http/Controllers/Profile/`.
- **Known pitfalls:**
  - Concurrency race on direct conversation creation: when both users create a direct conversation at the exact same moment, database transaction locking or catch-and-retry must prevent duplicate conversation records.
  - PostgreSQL bigint casting: User IDs and Conversation IDs are big integers; preserve type consistency.
  - Soft deletes: Queries must automatically scope out soft-deleted conversations and messages unless explicitly restoring.
- **Config / environment:** No new environment variables required. Uses existing PostgreSQL database connection (`kliq` and `kliq_test`).
- **Deployment / rollback:**
  - Deployment: Run database migrations `php artisan migrate`.
  - Rollback: `php artisan migrate:rollback --step=3`.
- **Review findings:**
  - code-review v1 #1 — a reply's parent_message_id must belong to the active conversation → fixed 2026-10-29
  - code-review v1 #2 — message cursor pagination retrieves latest-first with chronological presentation → fixed 2026-10-29
  - code-review v1 #3 — idempotency keys must be scoped per-user and per-conversation → fixed 2026-10-29
  - code-review v1 #4 — conversation messages require composite index on (conversation_id, created_at) → fixed 2026-10-29
  - code-review v1 #5 — chat motion transitions require motion-safe prefix → fixed 2026-10-29
  - code-review v1 #6 — member user mapping must safely guard against null relation → fixed 2026-10-29
  - design-review v1 #1 — active reaction chips require accessible text-kliq-accent-on-tint token → fixed 2026-10-29
  - design-review v1 #2 — forward confirmation toast requires text-emerald-700 dark:text-emerald-400 for light mode contrast → fixed 2026-10-29

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | Direct conversations are strictly between exactly 2 participants | If 1-person notes or 3+ user DMs are supported, `type: direct` validation must change | SRS §3.3.1 |
| A-02 | Message text length cap of 5,000 characters is sufficient for text messages | If higher limits needed, validation rule can be adjusted without schema change | Kliq Messaging SRS |
| A-03 | Cursor pagination is preferred over offset pagination for message streams | If offset pagination is needed, additional query overhead occurs on large conversations | SRS §6.11 & Arch §4.13 |
| A-04 | Realtime WebSocket broadcast is completely deferred to T00004 | Sending messages succeeds synchronously with HTTP 201 without throwing if WebSockets are unconfigured | Ticket roadmap & context.md |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Idempotent direct conversation creation (`CreateOrGetDirectConversationHandler`) | Always creating a new conversation row on POST | In 1:1 direct messaging, users should share a single persistent conversation thread rather than fractured duplicate threads. |
| D-02 | Separate `ConversationMember` pivot table with unique constraint | Storing `user_one_id` and `user_two_id` directly on `conversations` table | `ConversationMember` generalizes cleanly to group conversations (T00015) and channel participants (T00005) without schema rewrites. |
| D-03 | Dispatch `MessageSent` application event after transaction commit | Broadcasting directly inside handler or omitting event entirely | Clean handoff: T00004 can attach a Broadcast listener to `MessageSent` without modifying T00003 handler code. |
| D-04 | Optional `Idempotency-Key` header with 24-hour cache | Mandatory idempotency key, or no idempotency protection | Web clients can safely omit header for simplicity while mobile/unstable network clients can supply UUID to guarantee single delivery. |
| D-05 | `strip_tags()` sanitization on message text content | Raw HTML storage, or markdown parser sanitization | Prevents stored cross-site scripting (XSS) at the persistence boundary while preserving plain text formatting and emojis. |
| D-06 | Composite index `(conversation_id, id)` on `messages` | Single column index on `conversation_id` | Allows index-only scans for chronological cursor paging without sorting overhead on large message tables. |
| D-07 | Return `{ "messages": [...], "meta": { ... } }` inside `ApiResponse::success($data)` | Modifying `ApiResponse` to add bespoke pagination wrapper | Preserves existing `ApiResponse::success()` signature and client unwrapping logic across all existing endpoints. |

### Open Questions

None. (All technical decisions resolved from SRS and existing project conventions).

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-10-29 | Initial | Created specification | Initial specification for T00003 Direct Messaging Basics | All |
| 1.1 | 2026-10-29 | Minor | Integrated message actions and scroll lock | Added reactions, edit, delete, forward, replies, attachments, and auto-scroll lock per user verification review | §4, §16 |
| 1.1 | 2026-10-29 | Minor | Review findings recorded | /webkit-fix T00003 --code-review (run v1): #1–#6 fixed with regression tests | §14 |
| 1.1 | 2026-10-29 | Minor | Review findings recorded | /webkit-fix T00003 --design-review (run v1): #1–#5 fixed, Modern Enhancement Ideas #1 & #2 applied | §14 |

