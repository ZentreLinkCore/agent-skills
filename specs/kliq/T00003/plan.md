# Implementation Plan — Direct Messaging Basics (1:1, text only, request/response)

<!--
TEMPLATE: implementation-plan (written by /webkit-specify beside spec.md; executed by /webkit-implement)
Ticket: T00003 (kliq)
Feature: Direct Messaging Basics (1:1, text only, request/response)
-->

## Metadata

| Field | Value |
| --- | --- |
| Project Name | kliq |
| Ticket Number | T00003 |
| Feature Name | Direct Messaging Basics (1:1, text only, request/response) |
| Specification | `.agents/specs/kliq/T00003/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 1 |
| Created Date | 2026-10-29 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `kliq` (resolved via `package.json` in `webapp/` + `composer.json` in `backend/`) |
| Backend | Laravel 11 (PHP 8.2+), PostgreSQL (`kliq` and `kliq_test`); folders: `app/Http/Controllers/Messaging/`, `app/Queries/Messaging/`, `app/Handlers/Messaging/`, `app/Http/Requests/Messaging/`, `app/Models/`, `app/Events/Messaging/` |
| Frontend | React 19 + TypeScript + Vite; folder: `webapp/src/module/messaging/`, extensions: `.ts`, `.tsx` |
| HTTP client | `webapp/app/axios/http.ts` — unwrapped response returning response `.data` directly |
| State | React hooks (`useState`, `useEffect`) and context inside `webapp/src/module/home/` and `webapp/src/module/messaging/` |
| Database conventions | Real foreign keys (`foreignId()->constrained()`), soft deletes (`deleted_at`), composite indexes |
| Design system | `webapp/src/components/ui/` (`Button`, `Input`, `Modal`, `Alert`) with semantic `--color-kliq-*` tokens |
| Reference implementation | `backend/app/Http/Controllers/Profile/ProfileController.php`, `backend/app/Queries/Profile/GetProfileQuery.php`, `backend/app/Handlers/Profile/UpdateProfileHandler.php` |
| Checks | Backend: `php -l` lint; Frontend: `npx tsc --noEmit`; Build check: `node .agents/scripts/check-changed.mjs` |
| Tests | Backend: `php artisan test --filter=Messaging` (using `kliq_test` disposable database); Frontend: `npm run test` (Vitest + React Testing Library) |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| `ApiResponse` | `backend/app/Http/Responses/ApiResponse.php` | `backend/app/Http/Responses/ApiResponse.php` | REUSE — central JSON envelope (`success`, `data`, `message`, `error_code`, `request_id`) |
| `ApiException` | `backend/app/Exceptions/ApiException.php` | `backend/app/Exceptions/ApiException.php` | REUSE — throw structured API exceptions for membership authorization rejection (403 `FORBIDDEN`) |
| `User` model | `backend/app/Models/User.php` | `backend/app/Models/User.php` | EXTEND — add `conversations()` and `messages()` reciprocal relationships |
| `Profile` model | `backend/app/Models/Profile.php` | `backend/app/Models/Profile.php` | REUSE — eager-load participant display name, status, and avatar |
| `http` client | `webapp/app/axios/http.ts` | `webapp/app/axios/http.ts` | REUSE — client for API network requests |
| `Modal`, `Button`, `Input` | `webapp/src/components/ui/` | `webapp/src/components/ui/index.ts` | REUSE — modal dialogs, buttons, inputs adhering to Kliq design tokens |
| `PublicProfileModal` | `webapp/src/module/profile/components/PublicProfileModal.tsx` | `webapp/src/module/profile/components/PublicProfileModal.tsx` | EXTEND — add "Message" button to initiate/open direct conversation |
| `MessagesView` | `webapp/src/module/home/components/MessagesView.tsx` | `webapp/src/module/home/components/MessagesView.tsx` | EXTEND — replace mock chat messages with live direct messaging components |
| `Conversation` model & migration | `backend/app/Models/Conversation.php` | NONE | CREATE — core conversation entity model and migration |
| `ConversationMember` model & migration | `backend/app/Models/ConversationMember.php` | NONE | CREATE — membership pivot entity model and migration |
| `Message` model & migration | `backend/app/Models/Message.php` | NONE | CREATE — message entity model and migration |
| `MessageSent` Event | `backend/app/Events/Messaging/MessageSent.php` | NONE | CREATE — event dispatched on message commit for future T00004 broadcast |
| `CreateOrGetDirectConversationHandler` | `backend/app/Handlers/Messaging/` | NONE | CREATE — transactional conversation creation and idempotency logic |
| `SendMessageHandler` | `backend/app/Handlers/Messaging/` | NONE | CREATE — text sanitization, idempotency caching, and message write logic |
| `GetConversationsQuery` | `backend/app/Queries/Messaging/` | NONE | CREATE — user conversation listing with member and last message eager loading |
| `GetMessagesQuery` | `backend/app/Queries/Messaging/` | NONE | CREATE — cursor-paginated message history query |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `backend/database/migrations/2026_10_29_110000_create_conversations_table.php` | Create | TASK-01 | FR-01, SC-01 |
| 2 | `backend/database/migrations/2026_10_29_110100_create_conversation_members_table.php` | Create | TASK-01 | FR-01, SC-01 |
| 3 | `backend/database/migrations/2026_10_29_110200_create_messages_table.php` | Create | TASK-01 | FR-05, SC-03 |
| 4 | `backend/tests/Feature/Messaging/MessagingSchemaTest.php` | Create | TASK-01 | FR-01, FR-05 |
| 5 | `backend/app/Models/Conversation.php` | Create | TASK-02 | FR-01, FR-02 |
| 6 | `backend/app/Models/ConversationMember.php` | Create | TASK-02 | FR-01, FR-07 |
| 7 | `backend/app/Models/Message.php` | Create | TASK-02 | FR-04, FR-05 |
| 8 | `backend/app/Models/User.php` | Modify | TASK-02 | FR-01, FR-05 |
| 9 | `backend/database/factories/ConversationFactory.php` | Create | TASK-02 | FR-01 |
| 10 | `backend/database/factories/ConversationMemberFactory.php` | Create | TASK-02 | FR-01 |
| 11 | `backend/database/factories/MessageFactory.php` | Create | TASK-02 | FR-05 |
| 12 | `backend/tests/Unit/MessagingModelTest.php` | Create | TASK-02 | FR-01, FR-05 |
| 13 | `backend/app/Events/Messaging/MessageSent.php` | Create | TASK-03 | FR-05, AC-32 |
| 14 | `backend/app/Http/Requests/Messaging/CreateConversationRequest.php` | Create | TASK-04 | FR-01, EC-01 |
| 15 | `backend/app/Handlers/Messaging/CreateOrGetDirectConversationHandler.php` | Create | TASK-04 | FR-01, SC-01, D-01 |
| 16 | `backend/tests/Unit/CreateOrGetDirectConversationHandlerTest.php` | Create | TASK-04 | FR-01, AC-01..05 |
| 17 | `backend/app/Queries/Messaging/GetConversationsQuery.php` | Create | TASK-05 | FR-03, AC-09..11 |
| 18 | `backend/app/Queries/Messaging/GetConversationDetailQuery.php` | Create | TASK-05 | FR-02, AC-06..08 |
| 19 | `backend/tests/Unit/GetConversationsQueryTest.php` | Create | TASK-05 | FR-03, AC-09..11 |
| 20 | `backend/app/Http/Requests/Messaging/SendMessageRequest.php` | Create | TASK-06 | FR-05, EC-02 |
| 21 | `backend/app/Handlers/Messaging/SendMessageHandler.php` | Create | TASK-06 | FR-05, FR-06, D-04, D-05 |
| 22 | `backend/tests/Unit/SendMessageHandlerTest.php` | Create | TASK-06 | FR-05, FR-06, AC-16..22 |
| 23 | `backend/app/Queries/Messaging/GetMessagesQuery.php` | Create | TASK-07 | FR-04, AC-12..15 |
| 24 | `backend/tests/Unit/GetMessagesQueryTest.php` | Create | TASK-07 | FR-04, AC-12..15 |
| 25 | `backend/app/Http/Controllers/Messaging/ConversationController.php` | Create | TASK-08 | FR-01, FR-02, FR-03 |
| 26 | `backend/app/Http/Controllers/Messaging/MessageController.php` | Create | TASK-08 | FR-04, FR-05 |
| 27 | `backend/routes/api/messaging.php` | Create | TASK-08 | FR-01..FR-05 |
| 28 | `backend/routes/api.php` | Modify | TASK-08 | FR-01..FR-05 |
| 29 | `backend/tests/Feature/Messaging/ConversationEndpointTest.php` | Create | TASK-09 | AC-01..AC-11 |
| 30 | `backend/tests/Feature/Messaging/MessageEndpointTest.php` | Create | TASK-10 | AC-12..AC-22, AC-32 |
| 31 | `webapp/src/module/messaging/types.ts` | Create | TASK-11 | FR-08 |
| 32 | `webapp/src/module/messaging/api/messaging.api.ts` | Create | TASK-11 | FR-08 |
| 33 | `webapp/src/module/messaging/api/messaging.api.test.ts` | Create | TASK-11 | FR-08 |
| 34 | `webapp/src/module/messaging/components/ConversationList.tsx` | Create | TASK-12 | FR-08, AC-23 |
| 35 | `webapp/src/module/messaging/components/ConversationList.test.tsx` | Create | TASK-12 | FR-08, AC-23 |
| 36 | `webapp/src/module/messaging/components/ChatWindow.tsx` | Create | TASK-13 | FR-08, AC-24..26 |
| 37 | `webapp/src/module/messaging/components/ChatWindow.test.tsx` | Create | TASK-13 | FR-08, AC-24..26 |
| 38 | `webapp/src/module/home/components/MessagesView.tsx` | Modify | TASK-14 | FR-08, AC-23..26 |
| 39 | `webapp/src/module/home/components/MessagesView.test.tsx` | Create | TASK-14 | FR-08, AC-23..26 |
| 40 | `webapp/src/module/profile/components/PublicProfileModal.tsx` | Modify | TASK-15 | FR-08, AC-27 |
| 41 | `webapp/src/module/profile/components/PublicProfileModal.test.tsx` | Modify | TASK-15 | FR-08, AC-27 |
| 42 | `backend/tests/Feature/Messaging/DirectMessagingLifecycleTest.php` | Create | TASK-16 | SC-01..SC-05, AC-01..32 |

---

## 4. Phase 1 — Preparation

- **Goal:** Establish database schema for conversations, members, and messages, and configure Eloquent models, factories, and relationships.
- **Exit check:** `php artisan migrate:fresh` runs all three migrations cleanly, and `MessagingSchemaTest` and `MessagingModelTest` pass.

- [x] **TASK-01 — Database migrations for conversations, conversation_members, and messages**
  - **Files:**
    - `backend/database/migrations/2026_10_29_110000_create_conversations_table.php` (Create)
    - `backend/database/migrations/2026_10_29_110100_create_conversation_members_table.php` (Create)
    - `backend/database/migrations/2026_10_29_110200_create_messages_table.php` (Create)
    - `backend/tests/Feature/Messaging/MessagingSchemaTest.php` (Create)
  - **Change:**
    - `conversations`: columns `id`, `type` (varchar(20) default 'direct'), `title` (nullable), `created_by` (foreignId constrained users cascade), timestamps, `deleted_at` (soft deletes).
    - `conversation_members`: columns `id`, `conversation_id` (foreignId constrained conversations cascade), `user_id` (foreignId constrained users cascade), `role` (varchar(20) default 'member'), `joined_at`, `left_at` (nullable), timestamps; unique index on `(conversation_id, user_id)`.
    - `messages`: columns `id`, `conversation_id` (foreignId constrained conversations cascade), `channel_id` (nullable indexed), `sender_id` (foreignId constrained users cascade), `parent_message_id` (nullable foreignId constrained messages set null), `type` (varchar(20) default 'text'), `content` (text), `metadata` (jsonb nullable), `edited_at` (nullable), timestamps, `deleted_at`; composite index on `(conversation_id, id)`.
  - **Test:** `backend/tests/Feature/Messaging/MessagingSchemaTest.php` — verifies table existence, columns, types, foreign key cascades, and composite indexes.
  - **Covers:** FR-01, FR-05, SC-01, SC-03, NFR-03
  - **Depends on:** None
  - **Done when:** `php artisan test --filter=MessagingSchemaTest` passes green.

- [x] **TASK-02 — Eloquent models, relationships, and factories**
  - **Files:**
    - `backend/app/Models/Conversation.php` (Create)
    - `backend/app/Models/ConversationMember.php` (Create)
    - `backend/app/Models/Message.php` (Create)
    - `backend/app/Models/User.php` (Modify)
    - `backend/database/factories/ConversationFactory.php` (Create)
    - `backend/database/factories/ConversationMemberFactory.php` (Create)
    - `backend/database/factories/MessageFactory.php` (Create)
    - `backend/tests/Unit/MessagingModelTest.php` (Create)
  - **Change:**
    - `Conversation`: `$fillable = ['type', 'title', 'created_by']`, `SoftDeletes`, relations `members(): HasMany`, `users(): BelongsToMany`, `messages(): HasMany`, `createdBy(): BelongsTo`.
    - `ConversationMember`: `$fillable = ['conversation_id', 'user_id', 'role', 'joined_at', 'left_at']`, relations `conversation(): BelongsTo`, `user(): BelongsTo`.
    - `Message`: `$fillable = ['conversation_id', 'channel_id', 'sender_id', 'parent_message_id', 'type', 'content', 'metadata', 'edited_at']`, `SoftDeletes`, casts `metadata` to `array`, relations `conversation(): BelongsTo`, `sender(): BelongsTo`.
    - `User`: add `conversationMembers(): HasMany`, `conversations(): BelongsToMany`, `messages(): HasMany`.
  - **Test:** `backend/tests/Unit/MessagingModelTest.php` — asserts Eloquent relationship navigation and attribute casting.
  - **Covers:** FR-01, FR-05
  - **Depends on:** TASK-01
  - **Done when:** `php artisan test --filter=MessagingModelTest` passes green.

- [x] **TASK-03 — MessageSent application event**
  - **Files:**
    - `backend/app/Events/Messaging/MessageSent.php` (Create)
  - **Change:** Create event `MessageSent` taking `public readonly Message $message`, prepared for future broadcasting in T00004.
  - **Test:** None — plain DTO event class.
  - **Covers:** FR-05, AC-32, D-03
  - **Depends on:** TASK-02
  - **Done when:** File passes `php -l`.

---

## 5. Phase 2 — Backend

- **Goal:** Implement conversation creation, detail retrieval, conversation listing, message history retrieval, message sending with HTML stripping and idempotency caching, and mount routes under `/api/v1/conversations`.
- **Exit check:** All backend unit and feature tests pass (`php artisan test --filter=Messaging`).

- [x] **TASK-04 — Direct conversation creation and idempotency Handler & FormRequest**
  - **Files:**
    - `backend/app/Http/Requests/Messaging/CreateConversationRequest.php` (Create)
    - `backend/app/Handlers/Messaging/CreateOrGetDirectConversationHandler.php` (Create)
    - `backend/tests/Unit/CreateOrGetDirectConversationHandlerTest.php` (Create)
  - **Change:**
    - `CreateConversationRequest`: validates `type: 'required|string|in:direct'`, `user_ids: 'required|array|size:1'`, `user_ids.0: 'required|integer|exists:users,id'`; custom rule ensuring `user_ids.0 != $this->user()->id` and recipient account is active.
    - `CreateOrGetDirectConversationHandler::execute(User $user, int $recipientId)`: queries for an existing direct conversation containing both members; if found, returns `['conversation' => $conv, 'is_new' => false]`; if not found, wraps in `DB::transaction()` to create conversation and two member rows, returning `['conversation' => $newConv, 'is_new' => true]`. Handles concurrency catch-and-retry.
  - **Test:** `backend/tests/Unit/CreateOrGetDirectConversationHandlerTest.php` — asserts new conversation creation, idempotent return of existing conversation for both users, and self-conversation prevention.
  - **Covers:** FR-01, SC-01, D-01, AC-01..05, EC-01
  - **Depends on:** TASK-02
  - **Done when:** `php artisan test --filter=CreateOrGetDirectConversationHandlerTest` passes green.

- [x] **TASK-05 — Conversation listing and detail Queries**
  - **Files:**
    - `backend/app/Queries/Messaging/GetConversationsQuery.php` (Create)
    - `backend/app/Queries/Messaging/GetConversationDetailQuery.php` (Create)
    - `backend/tests/Unit/GetConversationsQueryTest.php` (Create)
  - **Change:**
    - `GetConversationsQuery::execute(User $user, int $perPage = 20)`: retrieves conversations where user is an active member, eager loads other participant's profile and latest message, orders by latest message timestamp descending.
    - `GetConversationDetailQuery::execute(User $user, int $conversationId)`: verifies membership (throws `ApiException` 403 `FORBIDDEN` if non-member); returns conversation attributes, other member presentation profile, and member list.
  - **Test:** `backend/tests/Unit/GetConversationsQueryTest.php` — asserts listing order, profile data inclusion, empty array handling, and non-member 403.
  - **Covers:** FR-02, FR-03, FR-07, AC-06..11
  - **Depends on:** TASK-02
  - **Done when:** `php artisan test --filter=GetConversationsQueryTest` passes green.

- [x] **TASK-06 — Send message Handler, FormRequest, and Idempotency guard**
  - **Files:**
    - `backend/app/Http/Requests/Messaging/SendMessageRequest.php` (Create)
    - `backend/app/Handlers/Messaging/SendMessageHandler.php` (Create)
    - `backend/tests/Unit/SendMessageHandlerTest.php` (Create)
  - **Change:**
    - `SendMessageRequest`: validates `type: 'required|string|in:text'`, `content: 'required|string|min:1|max:5000'`.
    - `SendMessageHandler::execute(User $user, int $conversationId, array $data, ?string $idempotencyKey = null)`:
      - Verifies caller membership in conversation; throws `ApiException` 403 `FORBIDDEN` if not a member.
      - If `$idempotencyKey` provided, checks cache `idempotency:msg:{$user->id}:{$idempotencyKey}`; returns cached data if found.
      - Sanitizes content with `strip_tags()`.
      - Creates `Message` inside a database transaction, updates conversation `updated_at`.
      - Dispatches `MessageSent` event after transaction commit.
      - Caches response under `$idempotencyKey` for 24h if provided.
      - Returns formatted message payload with sender profile.
  - **Test:** `backend/tests/Unit/SendMessageHandlerTest.php` — asserts message persistence, HTML stripping, non-member rejection, and idempotency key caching.
  - **Covers:** FR-05, FR-06, FR-07, SC-04, D-04, D-05, AC-16..22, AC-32
  - **Depends on:** TASK-02, TASK-03
  - **Done when:** `php artisan test --filter=SendMessageHandlerTest` passes green.

- [x] **TASK-07 — Cursor-paginated message history Query**
  - **Files:**
    - `backend/app/Queries/Messaging/GetMessagesQuery.php` (Create)
    - `backend/tests/Unit/GetMessagesQueryTest.php` (Create)
  - **Change:**
    - `GetMessagesQuery::execute(User $user, int $conversationId, int $limit = 50, ?string $cursor = null)`:
      - Verifies caller membership (throws 403 `FORBIDDEN` if not member).
      - Executes `cursorPaginate($limit)` on `messages` table ordered by `id asc`, eager-loading `sender.profile`.
      - Formats response as `{ "messages": [...], "meta": { "per_page": $limit, "next_cursor": ..., "prev_cursor": ... } }`.
  - **Test:** `backend/tests/Unit/GetMessagesQueryTest.php` — asserts chronological order, sender profile inclusion, cursor pagination forward traversal, and non-member 403.
  - **Covers:** FR-04, FR-07, SC-03, D-06, D-07, AC-12..15
  - **Depends on:** TASK-02
  - **Done when:** `php artisan test --filter=GetMessagesQueryTest` passes green.

- [x] **TASK-08 — Controllers, routes, and API mounting**
  - **Files:**
    - `backend/app/Http/Controllers/Messaging/ConversationController.php` (Create)
    - `backend/app/Http/Controllers/Messaging/MessageController.php` (Create)
    - `backend/routes/api/messaging.php` (Create)
    - `backend/routes/api.php` (Modify)
  - **Change:**
    - `ConversationController`: thin controller with `index()`, `store()`, `show()`. Returns HTTP 201 for new conversation, 200 for existing.
    - `MessageController`: thin controller with `index()` and `store()`. Reads optional `Idempotency-Key` header in `store()`.
    - `routes/api/messaging.php`: routes for `GET /`, `POST /`, `GET /{conversation}`, `GET /{conversation}/messages`, `POST /{conversation}/messages` (`throttle:30,1`).
    - `routes/api.php`: mounts `messaging.php` under `Route::prefix('conversations')->name('conversations.')` protected by `auth:sanctum` and `account.active`.
  - **Test:** `php artisan route:list --path=api/v1/conversations` lists all 5 endpoints.
  - **Covers:** FR-01..FR-05
  - **Depends on:** TASK-04, TASK-05, TASK-06, TASK-07
  - **Done when:** `php artisan route:list --path=api/v1/conversations` shows all routes mapped to ConversationController and MessageController.

- [x] **TASK-09 — Conversation API Feature tests**
  - **Files:**
    - `backend/tests/Feature/Messaging/ConversationEndpointTest.php` (Create)
  - **Change:** Feature tests covering `POST /api/v1/conversations` (new 201, existing 200, self 422, non-existent user 422), `GET /api/v1/conversations` (list with other member profile, empty list), `GET /api/v1/conversations/{id}` (member 200, non-member 403, missing 404), unauthenticated 401.
  - **Test:** `backend/tests/Feature/Messaging/ConversationEndpointTest.php`
  - **Covers:** AC-01..AC-11, AC-28, AC-30
  - **Depends on:** TASK-08
  - **Done when:** `php artisan test --filter=ConversationEndpointTest` passes green.

- [x] **TASK-10 — Message API Feature tests**
  - **Files:**
    - `backend/tests/Feature/Messaging/MessageEndpointTest.php` (Create)
  - **Change:** Feature tests covering `POST /api/v1/conversations/{id}/messages` (send 201, HTML stripping, empty content 422, non-member 403, rate limiter 429, `Idempotency-Key` duplicate suppression), `GET /api/v1/conversations/{id}/messages` (chronological list 200, cursor traversal, non-member 403), event dispatch verification.
  - **Test:** `backend/tests/Feature/Messaging/MessageEndpointTest.php`
  - **Covers:** AC-12..AC-22, AC-28, AC-32
  - **Depends on:** TASK-08
  - **Done when:** `php artisan test --filter=MessageEndpointTest` passes green.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** Implement TypeScript client, conversation list, message thread feed, and composer in `webapp/src/module/messaging/`, integrate them into `MessagesView.tsx`, and add a "Message" button to `PublicProfileModal.tsx`.
- **Exit check:** All Vitest unit and component tests pass (`npm run test -- messaging`).

- [x] **TASK-11 — TypeScript types and messaging API client**
  - **Files:**
    - `webapp/src/module/messaging/types.ts` (Create)
    - `webapp/src/module/messaging/api/messaging.api.ts` (Create)
    - `webapp/src/module/messaging/api/messaging.api.test.ts` (Create)
  - **Change:**
    - `types.ts`: interfaces for `DirectConversation`, `ConversationMember`, `DirectMessage`, `SendMessagePayload`, `CreateConversationPayload`, `PaginatedMessages`.
    - `messaging.api.ts`: methods `listConversations(perPage?)`, `getConversation(id)`, `createOrGetDirectConversation(userId)`, `listMessages(conversationId, limit?, cursor?)`, `sendMessage(conversationId, content, idempotencyKey?)`.
  - **Test:** `webapp/src/module/messaging/api/messaging.api.test.ts` — asserts API client methods, unwrapping, and error propagation.
  - **Covers:** FR-08
  - **Depends on:** TASK-08
  - **Done when:** `npx vitest run webapp/src/module/messaging/api/messaging.api.test.ts` passes green.

- [x] **TASK-12 — ConversationList component**
  - **Files:**
    - `webapp/src/module/messaging/components/ConversationList.tsx` (Create)
    - `webapp/src/module/messaging/components/ConversationList.test.tsx` (Create)
  - **Change:** Component rendering the list of conversations with search filter stub, user avatar with online ring, display name/username, last message snippet, relative timestamp, active selection highlighting, and loading skeleton / empty states.
  - **Test:** `webapp/src/module/messaging/components/ConversationList.test.tsx` — asserts rendering of conversation items, click selection callback, skeleton loader, and empty state.
  - **Covers:** FR-08, AC-23
  - **Depends on:** TASK-11
  - **Done when:** `npx vitest run webapp/src/module/messaging/components/ConversationList.test.tsx` passes green.

- [x] **TASK-13 — ChatWindow component**
  - **Files:**
    - `webapp/src/module/messaging/components/ChatWindow.tsx` (Create)
    - `webapp/src/module/messaging/components/ChatWindow.test.tsx` (Create)
  - **Change:** Component rendering conversation header with participant info, scrollable message history feed with sender avatars and bubbles, loading spinner, and message composer (textarea/input + submit button, disabled when sending or empty, Enter sends, Shift+Enter newline).
  - **Test:** `webapp/src/module/messaging/components/ChatWindow.test.tsx` — asserts message rendering, empty conversation state, input change, submission callback, and disabled states.
  - **Covers:** FR-08, AC-24..26
  - **Depends on:** TASK-11
  - **Done when:** `npx vitest run webapp/src/module/messaging/components/ChatWindow.test.tsx` passes green.

- [x] **TASK-14 — MessagesView integration**
  - **Files:**
    - `webapp/src/module/home/components/MessagesView.tsx` (Modify)
    - `webapp/src/module/home/components/MessagesView.test.tsx` (Create)
  - **Change:** Replace mock channels/messages in `MessagesView.tsx` with `ConversationList` and `ChatWindow`. Fetches conversation list on mount, manages selected conversation, loads message history, sends messages, updates latest message preview, and handles error states.
  - **Test:** `webapp/src/module/home/components/MessagesView.test.tsx` — verifies full mounting, conversation selection, and message send flow.
  - **Covers:** FR-08, AC-23..26
  - **Depends on:** TASK-12, TASK-13
  - **Done when:** `npx vitest run webapp/src/module/home/components/MessagesView.test.tsx` passes green.

- [x] **TASK-15 — PublicProfileModal direct message action button**
  - **Files:**
    - `webapp/src/module/profile/components/PublicProfileModal.tsx` (Modify)
    - `webapp/src/module/profile/components/PublicProfileModal.test.tsx` (Modify)
  - **Change:** Add "Send Message" action button in `PublicProfileModal` when viewing another user's profile. Clicking button calls `createOrGetDirectConversation(profile.user_id)`, closes modal, switches `homeNav` to `'messages'`, and sets the active conversation.
  - **Test:** `webapp/src/module/profile/components/PublicProfileModal.test.tsx` — asserts "Send Message" button rendering for other users, click trigger, and error handling.
  - **Covers:** FR-08, AC-27
  - **Depends on:** TASK-11, TASK-14
  - **Done when:** `npx vitest run webapp/src/module/profile/components/PublicProfileModal.test.tsx` passes green.

---

## 7. Phase 4 — Validation

- **Goal:** Run cross-boundary integration tests, full acceptance walk, and verify all test suites and changed-file checks pass without errors.
- **Exit check:** All PHPUnit tests and Vitest tests pass; `check-changed.mjs` and `tsc --noEmit` pass green.

- [x] **TASK-16 — Direct messaging end-to-end integration test**
  - **Files:**
    - `backend/tests/Feature/Messaging/DirectMessagingLifecycleTest.php` (Create)
  - **Change:** Full lifecycle test simulating: Alice and Bob register -> Alice opens Bob's profile and initiates direct conversation -> Alice sends message "Hello Bob" -> Bob lists conversations and sees conversation with Alice at top -> Bob reads message history -> Bob sends reply "Hi Alice" -> Alice reads history with cursor pagination -> Non-member Charlie attempts to read or post and receives 403 Forbidden.
  - **Test:** `backend/tests/Feature/Messaging/DirectMessagingLifecycleTest.php`
  - **Covers:** SC-01..SC-05, AC-01..AC-32
  - **Depends on:** TASK-09, TASK-10, TASK-14, TASK-15
  - **Done when:** `php artisan test --filter=DirectMessagingLifecycleTest` passes green.

- [x] **TASK-17 — Test suite execution and changed-file build check**
  - **Files:** None (Verification run)
  - **Change:** Run full backend and frontend test suites and verify all typechecks pass.
  - **Test:**
    - Backend: `php artisan test`
    - Frontend: `npm run test`
    - Types: `npx tsc --noEmit` in `webapp`
    - Changed files check: `node .agents/scripts/check-changed.mjs`
  - **Covers:** All ACs, NFR-01..NFR-05
  - **Depends on:** TASK-01..TASK-16
  - **Done when:** All test commands exit with status code 0.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | `php artisan test --filter=ConversationEndpointTest::test_create_direct_conversation_returns_201` | TASK-09 |
| AC-02 | Automated | `php artisan test --filter=ConversationEndpointTest::test_create_direct_conversation_is_idempotent` | TASK-09 |
| AC-03 | Automated | `php artisan test --filter=ConversationEndpointTest::test_recipient_initiating_direct_conversation_returns_same_conversation` | TASK-09 |
| AC-04 | Automated | `php artisan test --filter=ConversationEndpointTest::test_self_conversation_rejected_with_422` | TASK-09 |
| AC-05 | Automated | `php artisan test --filter=ConversationEndpointTest::test_invalid_user_id_rejected_with_422` | TASK-09 |
| AC-06 | Automated | `php artisan test --filter=ConversationEndpointTest::test_member_can_view_conversation_detail` | TASK-09 |
| AC-07 | Automated | `php artisan test --filter=ConversationEndpointTest::test_non_member_cannot_view_conversation_detail` | TASK-09 |
| AC-08 | Automated | `php artisan test --filter=ConversationEndpointTest::test_non_existent_conversation_returns_404` | TASK-09 |
| AC-09 | Automated | `php artisan test --filter=ConversationEndpointTest::test_list_conversations_ordered_by_latest_message` | TASK-09 |
| AC-10 | Automated | `php artisan test --filter=ConversationEndpointTest::test_list_conversations_empty_returns_200` | TASK-09 |
| AC-11 | Automated | `php artisan test --filter=ConversationEndpointTest::test_list_conversations_includes_other_user_profile` | TASK-09 |
| AC-12 | Automated | `php artisan test --filter=MessageEndpointTest::test_list_messages_returns_chronological_messages_with_cursor` | TASK-10 |
| AC-13 | Automated | `php artisan test --filter=MessageEndpointTest::test_list_messages_cursor_traversal` | TASK-10 |
| AC-14 | Automated | `php artisan test --filter=MessageEndpointTest::test_non_member_cannot_list_messages` | TASK-10 |
| AC-15 | Automated | `php artisan test --filter=MessageEndpointTest::test_list_messages_empty_conversation_returns_empty_array` | TASK-10 |
| AC-16 | Automated | `php artisan test --filter=MessageEndpointTest::test_member_can_send_text_message` | TASK-10 |
| AC-17 | Automated | `php artisan test --filter=MessageEndpointTest::test_message_content_html_tags_are_stripped` | TASK-10 |
| AC-18 | Automated | `php artisan test --filter=MessageEndpointTest::test_empty_or_whitespace_content_rejected_with_422` | TASK-10 |
| AC-19 | Automated | `php artisan test --filter=MessageEndpointTest::test_non_member_cannot_send_message` | TASK-10 |
| AC-20 | Automated | `php artisan test --filter=MessageEndpointTest::test_message_exceeding_5000_characters_rejected_with_422` | TASK-10 |
| AC-21 | Automated | `php artisan test --filter=MessageEndpointTest::test_message_with_idempotency_key_persists` | TASK-10 |
| AC-22 | Automated | `php artisan test --filter=MessageEndpointTest::test_message_duplicate_idempotency_key_returns_cached_response` | TASK-10 |
| AC-23 | Automated | `npx vitest run webapp/src/module/messaging/components/ConversationList.test.tsx` | TASK-12 |
| AC-24 | Automated | `npx vitest run webapp/src/module/messaging/components/ChatWindow.test.tsx` | TASK-13 |
| AC-25 | Automated | `npx vitest run webapp/src/module/home/components/MessagesView.test.tsx` | TASK-14 |
| AC-26 | Automated | `npx vitest run webapp/src/module/messaging/components/ChatWindow.test.tsx` | TASK-13 |
| AC-27 | Automated | `npx vitest run webapp/src/module/profile/components/PublicProfileModal.test.tsx` | TASK-15 |
| AC-28 | Automated | `php artisan test --filter=ConversationEndpointTest::test_unauthenticated_requests_return_401` | TASK-09 |
| AC-29 | Automated | `php artisan test --filter=MessagingSchemaTest::test_messages_composite_index_exists` | TASK-01 |
| AC-30 | Automated | `php artisan test --filter=ConversationEndpointTest::test_inactive_account_rejected_with_403` | TASK-09 |
| AC-31 | Automated | `php artisan test --filter=DirectMessagingLifecycleTest::test_concurrent_conversation_creation_safety` | TASK-16 |
| AC-32 | Automated | `php artisan test --filter=MessageEndpointTest::test_message_sent_dispatches_event` | TASK-10 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `cd backend && php artisan migrate` | After TASK-01 is implemented | `php artisan migrate:rollback --step=3` |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-29 | 1.0 | Created plan | All |

