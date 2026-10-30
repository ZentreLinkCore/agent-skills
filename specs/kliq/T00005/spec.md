# Feature Specification — Community & Text Channel Basics

## Metadata

| Field | Value |
| --- | --- |
| Project Name | kliq |
| Ticket Number | T00005 |
| Feature Name | Community & Text Channel Basics |
| Created Date | 2026-10-30 |
| Specification Version | 1.0 |
| Status | Draft |

---

## 1. Overview

- **What is being built:** The foundational Communities and Text Channels vertical slice (`communities`, `community_members`, and `channels` tables, REST endpoints under `/api/v1/communities` and `/api/v1/channels`, and the web client module under `webapp/src/module/community/`) supporting community creation, listing, joining, owner text-channel creation, and member channel messaging.
- **Problem it solves:** Kliq currently supports 1:1 direct messaging (`conversations` and `messages`) but has no multi-user community container, membership model, or topic-based text channels.
- **Why this feature exists:** Authenticated users need organized hangout communities with topic-specific text channels and role-enforced membership (`owner` vs `member`) so group discussions happen in persistent, structured spaces.

---

## 2. Objective

### Main Goals

1. Enable any authenticated active user to create a community (`public` or `private`), automatically assigning the creator as `owner` in `community_members` and provisioning a default `#general` text channel (`position = 0`).
2. Enable authenticated active users to list discoverable (`public`) and joined communities, view community details, and join `public` communities as a `member`.
3. Enable a community `owner` to create additional text channels within their community, and enable active community members (`owner` or `member`) to list channels, read cursor-paginated channel messages, and post text messages in a channel by reusing the `messages` table via `channel_id`.
4. Enforce server-side authorization via Laravel policies (`CommunityPolicy`, `ChannelPolicy`) and membership checks so non-members cannot read or post in community channels or view `private` communities.

### Expected Outcome

An authenticated user can open the Communities view (`/communities`), create a new community (becoming its `owner` with a default `#general` channel), browse and join public communities created by others, create new text channels in communities they own, and read and send messages inside any text channel belonging to a community where they hold active membership.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Community creation atomically persists the `communities` row, `owner` row in `community_members`, and default `general` row in `channels` | 100% atomic across all 3 tables | PHPUnit feature test `CommunityTest::test_user_can_create_community_with_owner_membership_and_default_channel` |
| SC-02 | Non-members are blocked from reading or posting channel messages and from viewing private communities | 100% of unauthorized requests return HTTP `403` with `error_code: "FORBIDDEN"` | PHPUnit feature tests in `CommunityTest`, `ChannelTest`, and `ChannelMessageTest` |
| SC-03 | Non-owners (`member` role) are blocked from creating channels in a community | 100% of member channel-creation requests return HTTP `403` with `error_code: "FORBIDDEN"` | PHPUnit feature test `ChannelTest::test_regular_member_cannot_create_channel` |
| SC-04 | Channel message listing supports cursor pagination ordered oldest-to-newest per page with `per_page` capped at `100` | `1 <= per_page <= 100`, valid `next_cursor` and `prev_cursor` | PHPUnit feature test `ChannelMessageTest::test_channel_messages_cursor_pagination` |
| SC-05 | Frontend unit and component tests for the community module pass with zero TypeScript or changed-file build errors | 100% passing Vitest suite, `npm run typecheck`, and `check-changed.mjs` | Vitest test run and `node .agents/scripts/check-changed.mjs` |

---

## 3. Background and Motivation

- **Current limitation:** In `webapp/src/module/home/pages/HomePage.tsx`, channel names (`general`, `dev-discussion`, `suggestions`) are static UI placeholders in local state, and `backend/routes/api.php` exposes only `auth`, `profile`, `users`, and `conversations` endpoints.
- **Business or technical reason:** Section 3.5 of the Kliq SRS specifies Discord-style communities containing topic channels with resource-scoped roles (`owner`, `member`) separate from system-wide `users.role`, while Section 6.19 and Database Spec B Section 9.27 require channel messages to reuse the existing `messages` table via `channel_id`.
- **Why this solution is needed:** Building a focused first slice (`owner` and `member` roles, `text` channels, and `messages.channel_id` reuse) establishes the canonical schema, policy boundary, and UI module so subsequent tickets (`T00006+`) can add custom roles, moderation, invitations, and announcement/private channels without schema rework.

---

## 4. Scope

### Included

- Database migrations creating `communities`, `community_members`, and `channels`, plus an alteration migration on `messages` making `conversation_id` nullable and adding the foreign key and composite indexes for `channel_id`.
- Eloquent models `Community`, `CommunityMember`, and `Channel` (with factories) and authorization policies `CommunityPolicy` and `ChannelPolicy`.
- Backend endpoints under `/api/v1`:
  - `GET /api/v1/communities` (list public communities and the caller's joined communities)
  - `POST /api/v1/communities` (create a community, owner membership, and default `#general` channel)
  - `GET /api/v1/communities/{community}` (get community details and member/role metadata)
  - `POST /api/v1/communities/{community}/join` (join a public community as `member`)
  - `GET /api/v1/communities/{community}/channels` (list text channels for a community member)
  - `POST /api/v1/communities/{community}/channels` (owner creates a text channel in a community)
  - `GET /api/v1/channels/{channel}/messages` (cursor-paginated channel messages for a community member)
  - `POST /api/v1/channels/{channel}/messages` (post a text message to a channel as a community member, with optional `Idempotency-Key` and `parent_message_id`)
- Web client `community` module (`webapp/src/module/community/`) integrated into `HomePage` and `/communities` routes: community list (joined + discoverable public communities), create community modal, join button, channel list sidebar, create channel modal (visible to `owner` only), and channel message feed + composer.

### Not Included

- Community `administrator` and `moderator` roles, custom role creation, and granular permission matrices — deferred to `T00006+`.
- `announcement` and `private` channel types and the `channel_members` table — deferred to `T00006+`.
- Community invitations, approval-based joining, leaving a community (`POST /communities/{community}/leave`), and removing/managing members — deferred to `T00006+`.
- Updating or deleting communities (`PATCH|DELETE /communities/{community}`) and updating or deleting channels (`PATCH|DELETE /channels/{channel}`) — deferred to `T00006+`.
- Channel message editing, deletion, reactions, attachments, and threads on channel messages — deferred to `T00006+`.
- WebSocket / Echo live broadcast delivery for channel messages — deferred to `T00006+` per `context.md` §1 and `touched-files.md` §4 (`routes/channels.php` and `app/echo.ts` belong to `T00004`).

---

## 5. User Flow

### Flow 1 — Create a Community and Default Channel (Authenticated User → Community Owner)

**Entry point:** Authenticated user clicks the **Communities** navigation item in `HomePage` (`/communities`) and clicks **New Community**.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Enters `name` (`"Music Enthusiasts"`), optional `description`, selects `visibility` (`"public"` or `"private"`), and submits. | Frontend calls `POST /api/v1/communities`. `StoreCommunityRequest` validates input; `CreateCommunityHandler` generates a unique `slug`, inserts `communities`, inserts `community_members` (`role = 'owner'`, `status = 'active'`), and inserts default channel `general` (`type = 'text'`, `position = 0`) inside `DB::transaction()`. | HTTP `201` returned with the new community (`my_role: "owner"`, `is_member: true`, `member_count: 1`) and its `#general` channel. Modal closes, community is selected, and `#general` opens. |

**Failure paths:**

- Step 1, when `name` is empty, exceeds 100 characters, or `visibility` is not `public` or `private`: Backend returns HTTP `422` (`error_code: "VALIDATION_ERROR"`, field messages in `errors`) → Modal stays open and displays the validation error message.
- Step 1, when the user is unauthenticated or deactivated: Backend returns HTTP `401` (`UNAUTHENTICATED`) or HTTP `403` (`ACCOUNT_DEactivated`) → Global auth interceptor handles session state.

### Flow 2 — Discover and Join a Public Community (Authenticated Non-Member → Member)

**Entry point:** Authenticated user views the **Discover Public Communities** section in `CommunitiesPage` (`/communities`).

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Opens `/communities`. | Frontend calls `GET /api/v1/communities`. `GetCommunitiesQuery` returns all non-deleted `public` communities plus any `private` communities where the user is an active member. | User sees their joined communities (`is_member: true`) and discoverable public communities (`is_member: false`). |
| 2 | Clicks **Join** on a public community where `is_member === false`. | Frontend calls `POST /api/v1/communities/{community}/join`. `JoinCommunityHandler` verifies `visibility === 'public'` and creates (or returns existing) `community_members` row with `role = 'member'`, `status = 'active'`. | HTTP `200` returned with updated community payload (`is_member: true`, `my_role: "member"`). Community moves to the user's joined list and loads its channels via `GET /api/v1/communities/{community}/channels`. |

**Failure paths:**

- Step 2, when the target community has `visibility === 'private'` and the caller is not a member: Backend returns HTTP `403` (`error_code: "FORBIDDEN"`, `message: "This action is unauthorized."`) → Error alert is displayed.
- Step 2, when `{community}` does not exist or is soft-deleted: Backend returns HTTP `404` (`error_code: "NOT_FOUND"`, `message: "Resource not found."`) → Error alert is displayed.

### Flow 3 — Create a Text Channel (Community Owner)

**Entry point:** Authenticated user who is the `owner` of the active community clicks **+ Add Channel** in the community's channel sidebar.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Enters `name` (`"music-chat"`), optional `description`, and submits. | Frontend calls `POST /api/v1/communities/{community}/channels` with `{ "name": "music-chat", "type": "text", "description": "..." }`. `CreateChannelHandler` authorizes via `CommunityPolicy::createChannel` (`role === 'owner'`), normalizes `slug`, computes next `position`, and inserts into `channels`. | HTTP `201` returned with the created channel object. Channel appears in the community's channel list and becomes active. |

**Failure paths:**

- Step 1, when the caller is a `member` (not `owner`) or not a member of the community: Backend returns HTTP `403` (`error_code: "FORBIDDEN"`, `message: "This action is unauthorized."`) → Error alert is displayed (in the UI, the **+ Add Channel** button is hidden for non-owners).
- Step 1, when `name` is blank, exceeds 60 characters, `type` is not `"text"`, or a channel with the same normalized `slug` already exists in that community: Backend returns HTTP `422` (`error_code: "VALIDATION_ERROR"`) → Modal displays validation error.

### Flow 4 — Read and Post Channel Messages (Community Owner or Member)

**Entry point:** Authenticated community member selects a text channel in the active community.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Clicks `#music-chat` in the channel list. | Frontend calls `GET /api/v1/channels/{channel}/messages?limit=50`. `GetChannelMessagesQuery` checks active membership in the channel's parent community via `ChannelPolicy::view`, then queries `messages` where `channel_id = {channel}` with cursor pagination (`orderBy('id', 'desc')`, reversed to chronological order). | HTTP `200` returned with `{ messages, meta: { per_page, next_cursor, prev_cursor } }`. Channel feed renders messages oldest-to-newest. |
| 2 | Types a message in the channel composer and presses **Send**. | Frontend calls `POST /api/v1/channels/{channel}/messages` with `{ "type": "text", "content": "Hello channel!" }` and `Idempotency-Key` header. `SendChannelMessageHandler` verifies membership via `ChannelPolicy::sendMessage`, sanitizes content, inserts `Message` with `channel_id = {channel}` and `conversation_id = null`, and returns the formatted message. | HTTP `201` returned with the newly created message (`channel_id`, `sender`, `reply_to`, `created_at`). Message is appended to the channel feed and composer clears. |

**Failure paths:**

- Step 1 or 2, when the caller is not an active member of the channel's community: Backend returns HTTP `403` (`error_code: "FORBIDDEN"`, `message: "This action is unauthorized."`) → Error banner shown.
- Step 2, when `content` is empty or whitespace/HTML-tags only, or exceeds 5000 characters: Backend returns HTTP `422` (`error_code: "VALIDATION_ERROR"`) → Error banner shown.

---

## 6. Functional Requirements

### FR-01 — Create Community with Owner Role and Default `#general` Channel

- **Requirement ID:** FR-01
- **Description:** Authenticated active users can create a community via `POST /api/v1/communities`.
- **Expected Behavior:** Validates `name` (required string, trimmed, 1–100 chars), `description` (nullable string, max 1000 chars), and `visibility` (optional string, `'public'` or `'private'`, defaults to `'public'`). Inside a single `DB::transaction()`, generates a unique URL-safe `slug` (kebab-case of `name` with a numeric/random suffix on collision), creates the `communities` row with `owner_id = $user->id` and `status = 'active'`, creates the `community_members` row (`community_id`, `user_id = $user->id`, `role = 'owner'`, `status = 'active'`, `joined_at = now()`), and creates a default `channels` row (`community_id`, `name = 'general'`, `slug = 'general'`, `type = 'text'`, `description = 'General discussion.'`, `created_by = $user->id`, `position = 0`). Returns HTTP `201` with `message: "Community created successfully."` and the community payload including `channels`.
- **Verified by:** AC-01, AC-02, AC-11

### FR-02 — List Communities and View Community Details

- **Requirement ID:** FR-02
- **Description:** Authenticated active users can list communities (`GET /api/v1/communities`) and fetch a single community (`GET /api/v1/communities/{community}`).
- **Expected Behavior:**
  - `GET /api/v1/communities` returns all non-deleted communities where `visibility = 'public'` OR the user has an active `community_members` row, ordered by whether the caller is a member (`is_member` desc) then `id` desc. Each item includes `id`, `name`, `slug`, `description`, `owner_id`, `visibility`, `status`, `member_count`, `is_member` (boolean), `my_role` (`'owner' | 'member' | null`), and `created_at`.
  - `GET /api/v1/communities/{community}` returns HTTP `404` (`NOT_FOUND`) if the community does not exist or is soft-deleted, HTTP `403` (`FORBIDDEN`) if `visibility === 'private'` and the caller is not an active member, and HTTP `200` otherwise with the community attributes plus `channels` (ordered by `position` asc, `id` asc when `is_member === true`, or empty array `[]` when `is_member === false`).
- **Verified by:** AC-03, AC-04, AC-05, AC-12

### FR-03 — Join Public Community

- **Requirement ID:** FR-03
- **Description:** Authenticated active users can join a public community via `POST /api/v1/communities/{community}/join`.
- **Expected Behavior:** Returns HTTP `404` (`NOT_FOUND`) if `{community}` does not exist or is soft-deleted. If `{community}` has `visibility === 'private'` and the caller is not already an active member, returns HTTP `403` (`FORBIDDEN`, `message: "This action is unauthorized."`). If the caller is already an active member (`owner` or `member`), returns HTTP `200` idempotently with `message: "Joined community successfully."` and the community detail payload without duplicating the `community_members` row or altering an `owner`'s role. Otherwise, inserts a `community_members` row (`role = 'member'`, `status = 'active'`, `joined_at = now()`) and returns HTTP `200` with `message: "Joined community successfully."` and the updated community detail payload (`is_member: true`, `my_role: "member"`).
- **Verified by:** AC-06, AC-07, AC-13

### FR-04 — List and Create Community Text Channels

- **Requirement ID:** FR-04
- **Description:** Active community members can list channels (`GET /api/v1/communities/{community}/channels`), and the community `owner` can create new text channels (`POST /api/v1/communities/{community}/channels`).
- **Expected Behavior:**
  - `GET /api/v1/communities/{community}/channels`: Returns HTTP `404` if `{community}` does not exist, HTTP `403` (`FORBIDDEN`) if the caller is not an active member of `{community}`, and HTTP `200` with `{ "channels": [...] }` ordered by `position` asc, `id` asc.
  - `POST /api/v1/communities/{community}/channels`: Returns HTTP `404` if `{community}` does not exist, HTTP `403` (`FORBIDDEN`) if the caller is not an active member with `role === 'owner'` in `{community}`. Validates `name` (required string, trimmed, 1–60 chars), `type` (optional string, must be `'text'`, defaults to `'text'`), and `description` (nullable string, max 500 chars). Normalizes `slug` via `Str::slug($name)`; if `slug` is empty after slugification or already exists among non-deleted channels in `{community}`, returns HTTP `422` (`VALIDATION_ERROR`). Assigns `position = (max(position) ?? -1) + 1` and `created_by = $user->id`. Returns HTTP `201` with `message: "Channel created successfully."` and the channel object.
- **Verified by:** AC-08, AC-09, AC-14

### FR-05 — List and Send Text Channel Messages

- **Requirement ID:** FR-05
- **Description:** Active members of a channel's parent community can list cursor-paginated messages (`GET /api/v1/channels/{channel}/messages`) and post text messages (`POST /api/v1/channels/{channel}/messages`) reusing the `messages` table with `channel_id`.
- **Expected Behavior:**
  - Both endpoints return HTTP `404` (`NOT_FOUND`) if `{channel}` or its parent community does not exist or is soft-deleted, and HTTP `403` (`FORBIDDEN`) if the caller is not an active member of `{channel}`'s community.
  - `GET /api/v1/channels/{channel}/messages`: Accepts optional `limit` (clamped to `1..100`, default `50`) and `cursor` query parameters. Queries `Message::where('channel_id', $channel->id)->with(['sender.profile', 'parentMessage.sender.profile'])->orderBy('id', 'desc')->cursorPaginate($limit, ['*'], 'cursor', $cursor)`, reverses items so each page is chronological (oldest-to-newest), and returns HTTP `200` with `{ "messages": [...], "meta": { "per_page": int, "next_cursor": string|null, "prev_cursor": string|null } }`.
  - `POST /api/v1/channels/{channel}/messages`: Validates `type` (`required|string|in:text`), `content` (`required|string|min:1|max:5000`), `parent_message_id` (`nullable|integer` existing in `messages` with `channel_id = {channel}`), and `metadata` (`nullable|array`). Strips HTML tags via `trim(strip_tags($content))`; if empty after sanitization, returns HTTP `422` (`VALIDATION_ERROR`). Supports optional `Idempotency-Key` header cached under `idempotency:ch_msg:{userId}:{channelId}:{key}` for 24 hours. Persists `Message` with `conversation_id = null`, `channel_id = $channel->id`, `sender_id = $user->id`, `type = 'text'`, `content`, `parent_message_id`, and `metadata`. Returns HTTP `201` with `message: "Message sent successfully."` and the formatted message payload (including `id`, `channel_id`, `conversation_id: null`, `sender_id`, `parent_message_id`, `type`, `content`, `metadata`, `edited_at`, `created_at`, `reply_to`, `sender`).
- **Verified by:** AC-10, AC-15, AC-16, AC-17

### FR-06 — Web Client Communities & Channels View

- **Requirement ID:** FR-06
- **Description:** The React web client provides a Communities view (`/communities`, `/communities/:communityId`, `/communities/:communityId/channels/:channelId`) accessible from the `HomePage` left navigation rail.
- **Expected Behavior:**
  - Renders loading, error, empty, and data states for the community list, channel list, and channel message feed.
  - Allows creating a community via `CreateCommunityModal` (`name`, `description`, `visibility`) and joining any listed public community where `is_member === false`.
  - Displays the selected community's channels; shows the **+ Add Channel** button and `CreateChannelModal` only when `my_role === 'owner'`.
  - Renders the selected channel's message history, supports loading older messages when `next_cursor` is present, and posts new messages via the channel composer.
- **Verified by:** AC-18, AC-19

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Server-side policy and membership enforcement on all 8 endpoints; HTML tag stripping on message content; rate limiting on message creation | 100% of endpoints inside `auth:sanctum` + `account.active`; `throttle:30,1` on `POST /channels/{channel}/messages` |
| NFR-02 | Performance | Indexed foreign keys and composite cursor index `['channel_id', 'id']` on `messages`; eager loading of `sender.profile` and `parentMessage.sender.profile` | Zero N+1 queries on community list, channel list, and channel message list (bounded query count regardless of page size up to 100) |
| NFR-03 | Scalability | Cursor-based pagination on channel messages (`cursorPaginate`) with hard cap of 100 rows per request | `1 <= limit <= 100` (default `50`) |
| NFR-04 | Maintainability | Strict Query / Handler / Action separation under `app/{Queries,Handlers,Actions}/Community/` and modular frontend under `webapp/src/module/community/` | Zero business queries inside controllers; 100% TypeScript `tsc -b` clean |
| NFR-05 | Reliability | Atomic multi-table community creation in `DB::transaction()`, unique `(community_id, user_id)` constraint for idempotent joins, and `Idempotency-Key` replay guard on channel messages | Duplicate join or duplicate message retry produces 1 database row |

---

## 8. Technical Design

### Architecture

- **Where it fits:** Backend `Community` domain (`backend/app/{Models,Policies,Queries/Community,Handlers/Community,Actions/Community,Http/Controllers/Community,Http/Requests/Community}`) and Frontend `community` module (`webapp/src/module/community/`), mounted into `HomePage` (`webapp/src/module/home/`).
- **Pattern followed:** Thin controllers returning `ApiResponse::success(...)` and delegating reads to static `Query::execute(...)` and writes to static `Handler::execute(...)` — reference: `backend/app/Http/Controllers/Messaging/MessageController.php`, `backend/app/Queries/Messaging/GetMessagesQuery.php`, `backend/app/Handlers/Messaging/SendMessageHandler.php`, and `webapp/src/module/messaging/api/messaging.api.ts`.
- **Context map note:** `context.md` v1 (2026-10-26) recorded "no Kliq code exists" prior to `T00001`–`T00004` implementation; Phase 2 verified the live `backend/` and `webapp/` repositories created by `T00001`–`T00004` and reuses their `ApiResponse`, `ApiException`, `Message`, `User`, and `http` client contracts.

| Component | Status | Path |
| --- | --- | --- |
| `Message` model | Reused | `backend/app/Models/Message.php` |
| `ApiResponse` / `ApiException` | Reused | `backend/app/Http/Responses/ApiResponse.php`, `backend/app/Exceptions/ApiException.php` |
| `Community` model | New | `backend/app/Models/Community.php` **(new)** |
| `CommunityMember` model | New | `backend/app/Models/CommunityMember.php` **(new)** |
| `Channel` model | New | `backend/app/Models/Channel.php` **(new)** |
| `CommunityPolicy` / `ChannelPolicy` | New | `backend/app/Policies/CommunityPolicy.php` **(new)**, `backend/app/Policies/ChannelPolicy.php` **(new)** |
| `EnsureCommunityMembershipAction` | New | `backend/app/Actions/Community/EnsureCommunityMembershipAction.php` **(new)** |
| Community Queries (4) | New | `backend/app/Queries/Community/{GetCommunitiesQuery,GetCommunityDetailQuery,GetChannelsQuery,GetChannelMessagesQuery}.php` **(new)** |
| Community Handlers (4) | New | `backend/app/Handlers/Community/{CreateCommunityHandler,JoinCommunityHandler,CreateChannelHandler,SendChannelMessageHandler}.php` **(new)** |
| Community Controllers (4) | New | `backend/app/Http/Controllers/Community/{CommunityController,CommunityMembershipController,ChannelController,ChannelMessageController}.php` **(new)** |
| Community FormRequests (3) | New | `backend/app/Http/Requests/Community/{StoreCommunityRequest,StoreChannelRequest,StoreChannelMessageRequest}.php` **(new)** |
| Community routes | New / Extended | `backend/routes/api/community.php` **(new)**, `backend/routes/api.php` (Extended — 1 loader line) |
| Frontend `community` module | New | `webapp/src/module/community/{types.ts,api/community.api.ts,components/CommunitiesView.tsx,components/CreateCommunityModal.tsx,components/CreateChannelModal.tsx}` **(new)** |
| Frontend `home` shell integration | Extended | `webapp/src/module/home/types.ts`, `webapp/src/module/home/route/home.routes.tsx`, `webapp/src/module/home/pages/HomePage.tsx` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `CommunitiesView` | `webapp/src/module/community/components/CommunitiesView.tsx` **(new)** | New | Main 3-pane community view: communities list (joined + discoverable public) with Join button, selected community's text channel list (with owner-only **+ Add Channel** trigger), and active channel message feed + composer with loading, empty, error, and cursor load-more states. |
| `CreateCommunityModal` | `webapp/src/module/community/components/CreateCommunityModal.tsx` **(new)** | New | Modal form using `@/src/components/ui` (`Modal`, `Input`, `Button`, `Alert`) to submit `name`, `description`, and `visibility` (`public` / `private`). |
| `CreateChannelModal` | `webapp/src/module/community/components/CreateChannelModal.tsx` **(new)** | New | Owner-only modal form using `@/src/components/ui` (`Modal`, `Input`, `Button`, `Alert`) to submit `name` and `description` (`type: "text"`). |
| `HomePage` | `webapp/src/module/home/pages/HomePage.tsx` | Extended | Adds `'communities'` navigation item in the left rail, parses `/communities` URLs, and renders `<CommunitiesView />` when `activeNav === 'communities'`. |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `communities` | `CommunitiesView` local state | `CommunitySummary[]` | On mount (`GET /api/v1/communities`), after community creation (`POST /api/v1/communities`), and after joining (`POST /api/v1/communities/{id}/join`) |
| `activeCommunity` | `CommunitiesView` local state | `CommunityDetail \| null` | On community selection (`GET /api/v1/communities/{id}`) or creation |
| `channels` | `CommunitiesView` local state | `CommunityChannel[]` | When `activeCommunity` is a joined community (`GET /api/v1/communities/{id}/channels`) or after channel creation (`POST /api/v1/communities/{id}/channels`) |
| `channelMessages` | `CommunitiesView` local state | `ChannelMessage[]` | On channel selection (`GET /api/v1/channels/{id}/messages`), load-more cursor fetch, or message send (`POST /api/v1/channels/{id}/messages`) |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| `CommunitiesView` mount | `GET /api/v1/communities` | Skeleton placeholders in community list | Populates `communities`; auto-selects URL community or first joined community | Renders `Alert` with `error.message` and retry button |
| Submit `CreateCommunityModal` | `POST /api/v1/communities` | Submit button `isLoading={true}` | Prepends community to `communities`, sets `activeCommunity` and `channels`, selects `#general`, closes modal | Displays field or general error in modal `Alert` |
| Click **Join** on public community | `POST /api/v1/communities/{community}/join` | Join button disabled with `"Joining..."` | Updates item in `communities` (`is_member: true`, `my_role: "member"`), loads community channels | Renders `Alert` banner with error message |
| Select joined community | `GET /api/v1/communities/{community}/channels` | Channel list skeleton | Populates `channels` and selects first channel (`#general`) | Renders `Alert` banner with error message |
| Submit `CreateChannelModal` | `POST /api/v1/communities/{community}/channels` | Submit button `isLoading={true}` | Appends channel to `channels`, selects it, closes modal | Displays validation or authorization error in modal `Alert` |
| Select channel / click **Load older messages** | `GET /api/v1/channels/{channel}/messages` | Message feed spinner / load-more button spinner | Replaces (or prepends on cursor load) `channelMessages` and updates `nextCursor` | Renders `Alert` banner in channel feed |
| Submit channel message composer | `POST /api/v1/channels/{channel}/messages` | Send button disabled while sending | Appends returned `ChannelMessage` to `channelMessages` and clears input | Renders `Alert` banner and preserves input text |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/communities` | `v1.communities.index` | `CommunityController@index` | `auth:sanctum`, `account.active` |
| `POST` | `/api/v1/communities` | `v1.communities.store` | `CommunityController@store` | `auth:sanctum`, `account.active` |
| `GET` | `/api/v1/communities/{community}` | `v1.communities.show` | `CommunityController@show` | `auth:sanctum`, `account.active` (public OR active member) |
| `POST` | `/api/v1/communities/{community}/join` | `v1.communities.join` | `CommunityMembershipController@join` | `auth:sanctum`, `account.active` (public community OR existing active member) |
| `GET` | `/api/v1/communities/{community}/channels` | `v1.communities.channels.index` | `ChannelController@index` | `auth:sanctum`, `account.active` (active community member: `owner` or `member`) |
| `POST` | `/api/v1/communities/{community}/channels` | `v1.communities.channels.store` | `ChannelController@store` | `auth:sanctum`, `account.active` (community `owner` only) |
| `GET` | `/api/v1/channels/{channel}/messages` | `v1.channels.messages.index` | `ChannelMessageController@index` | `auth:sanctum`, `account.active` (active member of channel's community) |
| `POST` | `/api/v1/channels/{channel}/messages` | `v1.channels.messages.store` | `ChannelMessageController@store` | `auth:sanctum`, `account.active`, `throttle:30,1` (active member of channel's community) |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `Community` | `backend/app/Models/Community.php` **(new)** | New | Eloquent model for `communities` with `SoftDeletes`, `owner()`, `members()`, and `channels()` relations. |
| `CommunityMember` | `backend/app/Models/CommunityMember.php` **(new)** | New | Eloquent model for `community_members` with role constants (`ROLE_OWNER = 'owner'`, `ROLE_MEMBER = 'member'`) and `STATUS_ACTIVE = 'active'`. |
| `Channel` | `backend/app/Models/Channel.php` **(new)** | New | Eloquent model for `channels` with `SoftDeletes`, `TYPE_TEXT = 'text'`, `community()`, `creator()`, and `messages()` relations. |
| `EnsureCommunityMembershipAction` | `backend/app/Actions/Community/EnsureCommunityMembershipAction.php` **(new)** | New | Shared action that resolves a user's active `CommunityMember` row for a `Community` (or throws `403 FORBIDDEN` when membership or `owner` role is required). |
| `CommunityPolicy` | `backend/app/Policies/CommunityPolicy.php` **(new)** | New | Enforces `view`, `join`, `viewChannels`, and `createChannel` authorization rules on `Community`. |
| `ChannelPolicy` | `backend/app/Policies/ChannelPolicy.php` **(new)** | New | Enforces `view` and `sendMessage` authorization rules on `Channel` via community membership. |
| `GetCommunitiesQuery` | `backend/app/Queries/Community/GetCommunitiesQuery.php` **(new)** | New | Lists public communities and the caller's joined communities with `member_count`, `is_member`, and `my_role`. |
| `GetCommunityDetailQuery` | `backend/app/Queries/Community/GetCommunityDetailQuery.php` **(new)** | New | Loads a single community, authorizes via `CommunityPolicy::view`, and returns community details + channels (when member). |
| `GetChannelsQuery` | `backend/app/Queries/Community/GetChannelsQuery.php` **(new)** | New | Authorizes via `CommunityPolicy::viewChannels` and returns ordered channels for a community. |
| `GetChannelMessagesQuery` | `backend/app/Queries/Community/GetChannelMessagesQuery.php` **(new)** | New | Authorizes via `ChannelPolicy::view` and returns cursor-paginated channel messages with `sender` and `reply_to`. |
| `CreateCommunityHandler` | `backend/app/Handlers/Community/CreateCommunityHandler.php` **(new)** | New | Creates community, owner membership, and `#general` channel inside `DB::transaction()`. |
| `JoinCommunityHandler` | `backend/app/Handlers/Community/JoinCommunityHandler.php` **(new)** | New | Authorizes via `CommunityPolicy::join` and idempotently creates an active `member` row in `community_members`. |
| `CreateChannelHandler` | `backend/app/Handlers/Community/CreateChannelHandler.php` **(new)** | New | Authorizes via `CommunityPolicy::createChannel`, validates slug uniqueness per community, and creates a `text` channel. |
| `SendChannelMessageHandler` | `backend/app/Handlers/Community/SendChannelMessageHandler.php` **(new)** | New | Authorizes via `ChannelPolicy::sendMessage`, sanitizes content, enforces idempotency cache, and persists a `Message` with `channel_id`. |
| `CommunityController` | `backend/app/Http/Controllers/Community/CommunityController.php` **(new)** | New | Handles `index`, `store`, and `show` for `/api/v1/communities`. |
| `CommunityMembershipController` | `backend/app/Http/Controllers/Community/CommunityMembershipController.php` **(new)** | New | Handles `join` for `/api/v1/communities/{community}/join`. |
| `ChannelController` | `backend/app/Http/Controllers/Community/ChannelController.php` **(new)** | New | Handles `index` and `store` for `/api/v1/communities/{community}/channels`. |
| `ChannelMessageController` | `backend/app/Http/Controllers/Community/ChannelMessageController.php` **(new)** | New | Handles `index` and `store` for `/api/v1/channels/{channel}/messages`. |
| `StoreCommunityRequest` | `backend/app/Http/Requests/Community/StoreCommunityRequest.php` **(new)** | New | Validates `POST /api/v1/communities` input (`name`, `description`, `visibility`). |
| `StoreChannelRequest` | `backend/app/Http/Requests/Community/StoreChannelRequest.php` **(new)** | New | Validates `POST /api/v1/communities/{community}/channels` input (`name`, `type`, `description`). |
| `StoreChannelMessageRequest` | `backend/app/Http/Requests/Community/StoreChannelMessageRequest.php` **(new)** | New | Validates `POST /api/v1/channels/{channel}/messages` input (`type`, `content`, `parent_message_id`, `metadata`). |

**Request / response contract** — `POST /api/v1/communities`

```jsonc
// Request
{
  "name": "Music Enthusiasts",
  "description": "Community for music discussions.",
  "visibility": "public"
}
```

```jsonc
// 201 Created
{
  "success": true,
  "message": "Community created successfully.",
  "data": {
    "id": 1,
    "name": "Music Enthusiasts",
    "slug": "music-enthusiasts",
    "description": "Community for music discussions.",
    "owner_id": 10,
    "visibility": "public",
    "status": "active",
    "member_count": 1,
    "is_member": true,
    "my_role": "owner",
    "created_at": "2026-10-30T12:00:00+00:00",
    "channels": [
      {
        "id": 1,
        "community_id": 1,
        "name": "general",
        "slug": "general",
        "type": "text",
        "description": "General discussion.",
        "position": 0,
        "created_by": 10,
        "created_at": "2026-10-30T12:00:00+00:00"
      }
    ]
  }
}
```

```jsonc
// 422 Error
{
  "success": false,
  "message": "Validation failed.",
  "error_code": "VALIDATION_ERROR",
  "errors": {
    "name": ["The name field is required."]
  },
  "request_id": "req_01j..."
}
```

**Request / response contract** — `GET /api/v1/communities`

```jsonc
// 200 Success
{
  "success": true,
  "message": "Operation completed successfully.",
  "data": {
    "communities": [
      {
        "id": 1,
        "name": "Music Enthusiasts",
        "slug": "music-enthusiasts",
        "description": "Community for music discussions.",
        "owner_id": 10,
        "visibility": "public",
        "status": "active",
        "member_count": 1,
        "is_member": true,
        "my_role": "owner",
        "created_at": "2026-10-30T12:00:00+00:00"
      }
    ]
  }
}
```

**Request / response contract** — `GET /api/v1/communities/{community}` and `POST /api/v1/communities/{community}/join`

```jsonc
// 200 Success
{
  "success": true,
  "message": "Operation completed successfully.", // or "Joined community successfully." on POST /join
  "data": {
    "id": 1,
    "name": "Music Enthusiasts",
    "slug": "music-enthusiasts",
    "description": "Community for music discussions.",
    "owner_id": 10,
    "visibility": "public",
    "status": "active",
    "member_count": 2,
    "is_member": true,
    "my_role": "member",
    "created_at": "2026-10-30T12:00:00+00:00",
    "channels": [
      {
        "id": 1,
        "community_id": 1,
        "name": "general",
        "slug": "general",
        "type": "text",
        "description": "General discussion.",
        "position": 0,
        "created_by": 10,
        "created_at": "2026-10-30T12:00:00+00:00"
      }
    ]
  }
}
```

```jsonc
// 403 Error (private community viewed/joined by non-member)
{
  "success": false,
  "message": "This action is unauthorized.",
  "error_code": "FORBIDDEN",
  "request_id": "req_01j..."
}
```

**Request / response contract** — `GET /api/v1/communities/{community}/channels` and `POST /api/v1/communities/{community}/channels`

```jsonc
// POST /api/v1/communities/{community}/channels Request
{
  "name": "music-chat",
  "type": "text",
  "description": "General music discussion."
}
```

```jsonc
// 201 Created (POST)
{
  "success": true,
  "message": "Channel created successfully.",
  "data": {
    "id": 2,
    "community_id": 1,
    "name": "music-chat",
    "slug": "music-chat",
    "type": "text",
    "description": "General music discussion.",
    "position": 1,
    "created_by": 10,
    "created_at": "2026-10-30T12:05:00+00:00"
  }
}
```

```jsonc
// 200 Success (GET)
{
  "success": true,
  "message": "Operation completed successfully.",
  "data": {
    "channels": [
      {
        "id": 1,
        "community_id": 1,
        "name": "general",
        "slug": "general",
        "type": "text",
        "description": "General discussion.",
        "position": 0,
        "created_by": 10,
        "created_at": "2026-10-30T12:00:00+00:00"
      }
    ]
  }
}
```

**Request / response contract** — `GET /api/v1/channels/{channel}/messages` and `POST /api/v1/channels/{channel}/messages`

```jsonc
// POST /api/v1/channels/{channel}/messages Request
{
  "type": "text",
  "content": "Anyone listening to the new synthwave album?",
  "parent_message_id": null,
  "metadata": null
}
```

```jsonc
// 201 Created (POST)
{
  "success": true,
  "message": "Message sent successfully.",
  "data": {
    "id": 42,
    "conversation_id": null,
    "channel_id": 2,
    "sender_id": 11,
    "parent_message_id": null,
    "type": "text",
    "content": "Anyone listening to the new synthwave album?",
    "metadata": null,
    "edited_at": null,
    "created_at": "2026-10-30T12:06:00+00:00",
    "reply_to": null,
    "sender": {
      "id": 11,
      "username": "alex_dev",
      "display_name": "Alex Developer",
      "avatar_url": null
    }
  }
}
```

```jsonc
// 200 Success (GET)
{
  "success": true,
  "message": "Operation completed successfully.",
  "data": {
    "messages": [
      {
        "id": 42,
        "conversation_id": null,
        "channel_id": 2,
        "sender_id": 11,
        "parent_message_id": null,
        "type": "text",
        "content": "Anyone listening to the new synthwave album?",
        "metadata": null,
        "edited_at": null,
        "created_at": "2026-10-30T12:06:00+00:00",
        "reply_to": null,
        "sender": {
          "id": 11,
          "username": "alex_dev",
          "display_name": "Alex Developer",
          "avatar_url": null
        }
      }
    ],
    "meta": {
      "per_page": 50,
      "next_cursor": null,
      "prev_cursor": null
    }
  }
}
```

**Processing logic**

1. **Create Community (`CreateCommunityHandler::execute`)**: Validate input via `StoreCommunityRequest`. Compute base slug with `Str::slug($data['name']) ?: 'community'`; if taken in `communities.slug` (including soft-deleted rows), append `-2`, `-3`, … until unique. In `DB::transaction()`, create `Community`, create `CommunityMember` (`role = 'owner'`, `status = 'active'`, `joined_at = now()`), and create default `Channel` (`name = 'general'`, `slug = 'general'`, `type = 'text'`, `description = 'General discussion.'`, `position = 0`, `created_by = $user->id`). Return formatted community detail with `channels`.
2. **Join Community (`JoinCommunityHandler::execute`)**: Load `Community` (or throw `ApiException('Resource not found.', 'NOT_FOUND', 404)`). Check `CommunityPolicy::join($user, $community)` (throws `ApiException('This action is unauthorized.', 'FORBIDDEN', 403)` if `visibility === 'private'` and user is not an active member). Inside `DB::transaction()`, find or create `CommunityMember` by `['community_id' => $community->id, 'user_id' => $user->id]` with defaults `['role' => 'member', 'status' => 'active', 'joined_at' => now()]`. Return `GetCommunityDetailQuery::execute($user, $community->id)`.
3. **Create Channel (`CreateChannelHandler::execute`)**: Load `Community` (or throw `404`). Check `CommunityPolicy::createChannel($user, $community)` (requires active membership with `role === 'owner'`; otherwise throw `403 FORBIDDEN`). Normalize `$slug = Str::slug($data['name'])`; if `$slug === ''` or `Channel::where('community_id', $community->id)->where('slug', $slug)->exists()`, throw `ValidationException::withMessages(['name' => ['A channel with a similar name already exists in this community.']])`. In `DB::transaction()`, compute `$nextPosition = ((int) Channel::where('community_id', $community->id)->max('position')) + 1` (or `0` when none exist) and create `Channel`.
4. **List / Send Channel Messages (`GetChannelMessagesQuery::execute`, `SendChannelMessageHandler::execute`)**: Load `Channel` with `community` (or throw `404` if channel or its community is missing/soft-deleted). Check `ChannelPolicy::view` / `ChannelPolicy::sendMessage` via `EnsureCommunityMembershipAction::execute($user, $channel->community)` (throws `403 FORBIDDEN` if not an active community member). For `SendChannelMessageHandler`, check `Idempotency-Key` cache, sanitize `content` with `trim(strip_tags($content))`, verify `parent_message_id` belongs to the same `channel_id` when provided, insert `Message` (`conversation_id = null`, `channel_id = $channel->id`), touch `$channel->touch()`, cache idempotent response for 24h, and return formatted payload.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| `communities` | New | Stores community containers (`name`, `slug`, `description`, `owner_id`, `visibility`, `status`, timestamps, `deleted_at`). |
| `community_members` | New | Stores per-community user memberships and roles (`owner`, `member`). |
| `channels` | New | Stores community channels (`community_id`, `name`, `slug`, `type`, `description`, `created_by`, `position`, timestamps, `deleted_at`). |
| `messages` | Extended | Existing table from `T00003`; `conversation_id` altered to nullable and `channel_id` given a foreign key to `channels(id)` and composite cursor indexes. |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| `communities.id` | `bigIncrements` | No | Auto | PK | New |
| `communities.name` | `string(100)` | No | — | — | New |
| `communities.slug` | `string(120)` | No | — | `unique` | New |
| `communities.description` | `text` | Yes | `null` | — | New |
| `communities.owner_id` | `foreignId` | No | — | FK → `users(id)` `cascadeOnDelete`, indexed | New (DB Spec B §9.23) |
| `communities.visibility` | `string(20)` | No | `'public'` | `index` | New (`'public' \| 'private'`) |
| `communities.status` | `string(20)` | No | `'active'` | `index` | New |
| `communities.created_at` / `updated_at` | `timestamps` | Yes | — | — | New |
| `communities.deleted_at` | `softDeletes` | Yes | `null` | — | New |
| `community_members.id` | `bigIncrements` | No | Auto | PK | New |
| `community_members.community_id` | `foreignId` | No | — | FK → `communities(id)` `cascadeOnDelete` | New |
| `community_members.user_id` | `foreignId` | No | — | FK → `users(id)` `cascadeOnDelete` | New |
| `community_members.role` | `string(20)` | No | `'member'` | `index(['community_id', 'role'])` | New (`'owner' \| 'member'`) |
| `community_members.status` | `string(20)` | No | `'active'` | `unique(['community_id', 'user_id'])` | New |
| `community_members.joined_at` | `timestamp` | Yes | `null` | — | New |
| `community_members.created_at` / `updated_at` | `timestamps` | Yes | — | — | New |
| `channels.id` | `bigIncrements` | No | Auto | PK | New |
| `channels.community_id` | `foreignId` | No | — | FK → `communities(id)` `cascadeOnDelete`, `index(['community_id', 'position'])` | New |
| `channels.name` | `string(60)` | No | — | — | New |
| `channels.slug` | `string(80)` | No | — | `index(['community_id', 'slug'])` | New |
| `channels.type` | `string(20)` | No | `'text'` | — | New (`'text'`) |
| `channels.description` | `text` | Yes | `null` | — | New |
| `channels.created_by` | `foreignId` | No | — | FK → `users(id)` `cascadeOnDelete` | New |
| `channels.position` | `unsignedInteger` | No | `0` | `index(['community_id', 'position'])` | New |
| `channels.created_at` / `updated_at` | `timestamps` | Yes | — | — | New |
| `channels.deleted_at` | `softDeletes` | Yes | `null` | — | New |
| `messages.conversation_id` | `foreignId` | Yes | `null` | FK → `conversations(id)` `cascadeOnDelete` | Extended (altered from NOT NULL to nullable) |
| `messages.channel_id` | `foreignId` | Yes | `null` | FK → `channels(id)` `cascadeOnDelete`, `index(['channel_id', 'id'])`, `index(['channel_id', 'created_at'])` | Extended (column existed from `T00003`; FK and composite indexes added) |

**Relationships:** `users` 1–N `communities` via `communities.owner_id`; `communities` 1–N `community_members` via `community_members.community_id`; `users` 1–N `community_members` via `community_members.user_id`; `communities` 1–N `channels` via `channels.community_id`; `channels` 1–N `messages` via `messages.channel_id`.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| `2026_10_30_100000_create_communities_table.php` **(new)** | `Schema::create('communities', ...)` | `Schema::dropIfExists('communities')` |
| `2026_10_30_100100_create_community_members_table.php` **(new)** | `Schema::create('community_members', ...)` with `unique(['community_id', 'user_id'])` | `Schema::dropIfExists('community_members')` |
| `2026_10_30_100200_create_channels_table.php` **(new)** | `Schema::create('channels', ...)` | `Schema::dropIfExists('channels')` |
| `2026_10_30_100300_alter_messages_for_channels_table.php` **(new)** | Alters `messages.conversation_id` to `nullable()->change()`, adds FK `channel_id` → `channels(id)` `cascadeOnDelete()`, adds indexes `['channel_id', 'id']` and `['channel_id', 'created_at']` | Drops FK on `channel_id`, drops the two composite indexes, deletes rows where `conversation_id` is null, and restores `conversation_id` `nullable(false)->change()` |

**Data backfill / seed:** N/A — new tables start empty and existing direct messages in `messages` already have non-null `conversation_id` and `channel_id = null`.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| None | N/A — all operations use the primary database and Laravel cache | N/A | N/A | N/A | N/A |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01, NFR-05 | Authenticated active user `U1` | `U1` sends `POST /api/v1/communities` with `{ "name": "Music Enthusiasts", "description": "Music talk", "visibility": "public" }` | Response is HTTP `201` with `data.name = "Music Enthusiasts"`, `data.slug = "music-enthusiasts"`, `data.owner_id = U1.id`, `data.visibility = "public"`, `data.is_member = true`, `data.my_role = "owner"`, `data.member_count = 1`, and `data.channels` containing 1 channel with `name = "general"`, `slug = "general"`, `type = "text"`, `position = 0` |
| AC-02 | FR-01, EC-05 | Community `"Music Enthusiasts"` (`slug = "music-enthusiasts"`) already exists | Another user sends `POST /api/v1/communities` with `{ "name": "Music Enthusiasts" }` | Response is HTTP `201` and `data.slug` is `"music-enthusiasts-2"` (unique slug generated without DB constraint failure) |
| AC-03 | FR-02, NFR-02 | Public community `C_pub` (owned by `U1`), private community `C_priv_joined` (where `U2` is a member), and private community `C_priv_other` (where `U2` is not a member) | `U2` sends `GET /api/v1/communities` | Response is HTTP `200`; `data.communities` contains `C_priv_joined` (`is_member: true`, `my_role: "member"`) and `C_pub` (`is_member: false`, `my_role: null`), and excludes `C_priv_other` |
| AC-04 | FR-02 | Public community `C_pub` where `U2` is not a member | `U2` sends `GET /api/v1/communities/{C_pub.id}` | Response is HTTP `200` with `data.id = C_pub.id`, `data.is_member = false`, `data.my_role = null`, and `data.channels = []` |
| AC-05 | FR-02, EC-03, NFR-01 | Private community `C_priv` where `U2` is not a member | `U2` sends `GET /api/v1/communities/{C_priv.id}` | Response is HTTP `403` with `{"success": false, "message": "This action is unauthorized.", "error_code": "FORBIDDEN"}` |
| AC-06 | FR-03, NFR-05 | Public community `C_pub` where `U2` is not a member | `U2` sends `POST /api/v1/communities/{C_pub.id}/join` twice | Both responses are HTTP `200` with `data.is_member = true`, `data.my_role = "member"`, `data.member_count = 2`, and `community_members` has exactly 1 row for `(C_pub.id, U2.id)` |
| AC-07 | FR-03, EC-03, NFR-01 | Private community `C_priv` where `U2` is not a member | `U2` sends `POST /api/v1/communities/{C_priv.id}/join` | Response is HTTP `403` with `{"success": false, "message": "This action is unauthorized.", "error_code": "FORBIDDEN"}` and no `community_members` row is created |
| AC-08 | FR-04 | Community `C1` where `U1` is `owner` | `U1` sends `POST /api/v1/communities/{C1.id}/channels` with `{ "name": "Music Chat", "type": "text", "description": "Synthwave discussion" }` | Response is HTTP `201` with `data.name = "Music Chat"`, `data.slug = "music-chat"`, `data.type = "text"`, `data.position = 1`, `data.created_by = U1.id` |
| AC-09 | FR-04, EC-03, NFR-01 | Community `C1` where `U2` is a `member` (`role = "member"`) and `U3` is a non-member | `U2` or `U3` sends `POST /api/v1/communities/{C1.id}/channels` with `{ "name": "announcements", "type": "text" }` and `U3` sends `GET /api/v1/communities/{C1.id}/channels` | All three requests return HTTP `403` with `error_code: "FORBIDDEN"` |
| AC-10 | FR-05 | Community `C1` with channel `CH1`, where `U2` is an active `member` | `U2` sends `POST /api/v1/channels/{CH1.id}/messages` with `{ "type": "text", "content": "<b>Hello</b> world" }` | Response is HTTP `201` with `data.channel_id = CH1.id`, `data.conversation_id = null`, `data.sender_id = U2.id`, `data.content = "Hello world"`, and `data.sender.username = U2.username` |
| AC-11 | FR-01, EC-01 | Authenticated user `U1` | `U1` sends `POST /api/v1/communities` with `{ "name": "", "visibility": "secret" }` | Response is HTTP `422` with `error_code: "VALIDATION_ERROR"` and validation errors for `name` and `visibility` |
| AC-12 | FR-02, EC-04 | Authenticated user `U1` | `U1` sends `GET /api/v1/communities/999999` (non-existent or soft-deleted ID) | Response is HTTP `404` with `{"success": false, "message": "Resource not found.", "error_code": "NOT_FOUND"}` |
| AC-13 | FR-03 | Community `C1` where `U1` is `owner` | `U1` sends `POST /api/v1/communities/{C1.id}/join` | Response is HTTP `200` and `U1`'s `my_role` remains `"owner"` |
| AC-14 | FR-04, EC-01 | Community `C1` where `U1` is `owner` and channel `slug = "general"` already exists | `U1` sends `POST /api/v1/communities/{C1.id}/channels` with `{ "name": "General", "type": "text" }` or `{ "name": "news", "type": "private" }` | Response is HTTP `422` with `error_code: "VALIDATION_ERROR"` |
| AC-15 | FR-05, EC-03, NFR-01 | Public community `C_pub` with channel `CH1`, where `U3` is not a member of `C_pub` | `U3` sends `GET /api/v1/channels/{CH1.id}/messages` or `POST /api/v1/channels/{CH1.id}/messages` | Both requests return HTTP `403` with `error_code: "FORBIDDEN"` |
| AC-16 | FR-05, EC-02, NFR-03 | Channel `CH1` with 3 messages (`M1`, `M2`, `M3`) and an empty channel `CH2` | Member `U2` sends `GET /api/v1/channels/{CH1.id}/messages?limit=2` and `GET /api/v1/channels/{CH2.id}/messages` | `CH1` returns `[M2, M3]` in chronological order with non-null `meta.next_cursor` (and fetching with `cursor` returns `[M1]`); `CH2` returns `data.messages = []` and `meta.next_cursor = null` |
| AC-17 | FR-05, EC-01, EC-05, NFR-05 | Channel `CH1` where `U2` is a member | `U2` sends `POST /api/v1/channels/{CH1.id}/messages` twice with header `Idempotency-Key: idem-123` and `{ "type": "text", "content": "Once" }`, and once with `{ "type": "text", "content": "   <script></script>   " }` | The two `idem-123` requests return identical payloads and insert 1 row in `messages`; the tag-only request returns HTTP `422` (`VALIDATION_ERROR`) |
| AC-18 | FR-06, NFR-04 | Authenticated user in `CommunitiesView` | User views communities list, creates a community via `CreateCommunityModal`, or clicks **Join** on a public community | `CommunitiesView` calls `communityApi.listCommunities`, `createCommunity`, and `joinCommunity`, updates the list, and shows **+ Add Channel** only when `activeCommunity.my_role === 'owner'` |
| AC-19 | FR-06, NFR-04 | Authenticated community member in `CommunitiesView` with active channel | User selects a channel, views messages, and submits the message composer | `CommunitiesView` calls `communityApi.listChannelMessages` and `sendChannelMessage`, renders messages chronologically, and appends the sent message |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | Empty/whitespace community `name`, invalid `visibility`, non-`text` channel `type`, duplicate channel `slug` within the same community, or message `content` that is empty after `strip_tags` | HTTP `422` with `error_code: "VALIDATION_ERROR"` and field-specific `errors` object | AC-11, AC-14, AC-17 |
| EC-02 | Empty data | A community has no messages in its `#general` channel, or a user has joined zero communities | `GET /channels/{id}/messages` returns `messages: []`, `next_cursor: null`; `CommunitiesView` renders explicit empty-state prompts | AC-16, AC-18 |
| EC-03 | Permission | Non-member attempts to read or post in a channel (even if the parent community is `public`), view/join a `private` community, or a `member` attempts to create a channel | HTTP `403` with `error_code: "FORBIDDEN"` and `message: "This action is unauthorized."` | AC-05, AC-07, AC-09, AC-15 |
| EC-04 | Failure | Request targets a non-existent or soft-deleted `{community}` or `{channel}` ID, or a `parent_message_id` from a different channel/conversation | HTTP `404` (`NOT_FOUND`) for missing/deleted community or channel; HTTP `422` (`VALIDATION_ERROR`) for cross-channel `parent_message_id` | AC-12, AC-14 |
| EC-05 | Unexpected behavior | Duplicate community name slug collision, owner or existing member calling `/join` again, or client retrying `POST /channels/{channel}/messages` with the same `Idempotency-Key` | Slug auto-increments (`-2`, `-3`); `/join` returns HTTP `200` idempotently keeping existing role; message retry returns cached 24h response without inserting a second row | AC-02, AC-06, AC-13, AC-17 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `Community`, `CommunityMember`, `Channel` models (`backend/tests/Unit/Community/CommunityModelsTest.php`) | Fillable fields, role/type constants, `SoftDeletes` traits, and Eloquent relation types (`owner`, `members`, `channels`, `messages`) | AC-01, AC-08, AC-10 |
| `communityApi` (`webapp/test/community/community.api.test.ts`) | All 8 API client functions (`listCommunities`, `createCommunity`, `getCommunity`, `joinCommunity`, `listChannels`, `createChannel`, `listChannelMessages`, `sendChannelMessage`), URL construction, `Idempotency-Key` header, and envelope unwrapping | AC-18, AC-19 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| Schema test (`backend/tests/Feature/Community/CommunitiesSchemaTest.php`) | `DisposableDatabaseTestCase` | `communities`, `community_members`, `channels`, and `messages` (`channel_id` FK and composite indexes) exist | AC-01, AC-08, AC-10 |
| `GET\|POST /api/v1/communities`, `GET /api/v1/communities/{community}`, `POST /api/v1/communities/{community}/join` (`backend/tests/Feature/Community/CommunityTest.php`) | Users `U1`, `U2`, `U3`; public and private communities | Creation with owner + `#general`, slug collision suffix, list filtering, show permissions, join idempotency, private join rejection, validation errors | AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-11, AC-12, AC-13 |
| `GET\|POST /api/v1/communities/{community}/channels` (`backend/tests/Feature/Community/ChannelTest.php`) | Community with `owner`, `member`, and non-member | Owner creates text channel with auto-incrementing `position`; duplicate slug rejected (`422`); member and non-member rejected (`403`); non-member channel list rejected (`403`) | AC-08, AC-09, AC-14 |
| `GET\|POST /api/v1/channels/{channel}/messages` (`backend/tests/Feature/Community/ChannelMessageTest.php`) | Community channel with owner, member, and non-member | Member and owner post and read messages; HTML stripped; cursor pagination order and `next_cursor`; `Idempotency-Key` deduplication; non-member rejected (`403`) | AC-10, AC-15, AC-16, AC-17 |
| Frontend `CommunitiesView` (`webapp/test/community/CommunitiesView.test.tsx`) | Mocked `http` client and `useAuth` | Renders loading, empty, error, and data states; creates community; joins public community; shows **+ Add Channel** only for `owner`; loads and sends channel messages | AC-18, AC-19 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Logged in as `johnlloyd` in the browser | Click **Communities** in the left rail → click **New Community** → create `"Synthwave Club"` (`public`) → click **+ Add Channel** → create `"track-ids"` → send `"First track!"` | Community is created with `#general`; `#track-ids` is added and selected; `"First track!"` appears in the feed | AC-01, AC-08, AC-10, AC-18, AC-19 |
| MT-02 | Logged in as a second user `alex_dev` | Open **Communities** → find `"Synthwave Club"` under Discover Public Communities → click **Join** → open `#track-ids` | `"Synthwave Club"` moves to Joined Communities with `member` badge, **+ Add Channel** button is hidden, and `"First track!"` is visible in `#track-ids` | AC-03, AC-06, AC-09, AC-18, AC-19 |

**Test command:** `cd backend && php artisan test --filter=Community` · `cd webapp && npm test -- test/community`

---

## 13. Security Considerations

### Authentication

- All 8 community and channel endpoints are registered inside the `Route::middleware(['auth:sanctum', 'account.active', 'throttle:60,1'])` group in `backend/routes/api.php`. Unauthenticated requests receive HTTP `401` (`error_code: "UNAUTHENTICATED"`). Deactivated users receive HTTP `403` (`error_code: "ACCOUNT_DEACTIVATED"`).

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Authenticated non-member | `POST /api/v1/communities`, `GET /api/v1/communities` (public + own joined), `GET /api/v1/communities/{community}` (public only), `POST /api/v1/communities/{community}/join` (public only) | HTTP `403` `{"success": false, "message": "This action is unauthorized.", "error_code": "FORBIDDEN", "request_id": "..."}` on private community view/join, channel list/create, and channel message list/send |
| Community `member` | All non-member actions + `GET /api/v1/communities/{community}` (including private), `GET /api/v1/communities/{community}/channels`, `GET /api/v1/channels/{channel}/messages`, `POST /api/v1/channels/{channel}/messages` | HTTP `403` `{"success": false, "message": "This action is unauthorized.", "error_code": "FORBIDDEN", "request_id": "..."}` on `POST /api/v1/communities/{community}/channels` |
| Community `owner` | All `member` actions + `POST /api/v1/communities/{community}/channels` | N/A — full access to all endpoints in this slice for their community |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `communities.name` | `required`, `string`, trimmed, `min:1`, `max:100` | HTTP `422` `VALIDATION_ERROR` |
| `communities.description` | `nullable`, `string`, trimmed, `max:1000` | HTTP `422` `VALIDATION_ERROR` |
| `communities.visibility` | `sometimes`, `string`, `in:public,private` | HTTP `422` `VALIDATION_ERROR` |
| `channels.name` | `required`, `string`, trimmed, `min:1`, `max:60`, non-empty `Str::slug(name)` unique within `community_id` | HTTP `422` `VALIDATION_ERROR` |
| `channels.type` | `sometimes`, `string`, `in:text` | HTTP `422` `VALIDATION_ERROR` |
| `channels.description` | `nullable`, `string`, trimmed, `max:500` | HTTP `422` `VALIDATION_ERROR` |
| `messages.type` | `required`, `string`, `in:text` | HTTP `422` `VALIDATION_ERROR` |
| `messages.content` | `required`, `string`, trimmed + `strip_tags` non-empty, `min:1`, `max:5000` | HTTP `422` `VALIDATION_ERROR` |
| `messages.parent_message_id` | `nullable`, `integer`, `Rule::exists('messages', 'id')->where('channel_id', $channelId)` | HTTP `422` `VALIDATION_ERROR` |
| `messages.metadata` | `nullable`, `array` | HTTP `422` `VALIDATION_ERROR` |

### Data Protection

- **Sensitive fields:** User password hashes, remember tokens, and email addresses are never included in community, channel, or message sender payloads (`sender` exposes only `id`, `username`, `display_name`, and `avatar_url`).
- **Exposure rules:** Private communities (`visibility = 'private'`) are completely omitted from `GET /api/v1/communities` for non-members and blocked with HTTP `403` on `GET /api/v1/communities/{community}`. Channel message content is sanitized via `strip_tags()` on write and escaped by React JSX on render.
- **Write protection:** `$request->validated()` is used on every write endpoint; `owner_id`, `role`, `status`, `slug`, and `created_by` are set server-side in Handlers, never from request input.

### API Security

- **Object access (IDOR):** Every `{community}` and `{channel}` route parameter is resolved against non-deleted rows and checked via `CommunityPolicy` / `ChannelPolicy` and `EnsureCommunityMembershipAction` against `$request->user()->id`. `parent_message_id` is scoped to the target `{channel}`'s `channel_id`.
- **Mass assignment:** Explicit `$fillable` arrays on `Community`, `CommunityMember`, and `Channel`; controllers pass `$request->validated()` only.
- **Rate limits:** All routes inherit `throttle:60,1` from the `v1` authenticated group, and `POST /api/v1/channels/{channel}/messages` applies `throttle:30,1` matching `POST /api/v1/conversations/{conversation}/messages`.

---

## 14. Implementation Notes

- **Conventions to follow:** `conditional/backend.md` (Query / Handler / Action, thin controllers, FormRequests), `conditional/database.md` (foreign keys with `constrained()->cascadeOnDelete()`, `SoftDeletes`), `conditional/frontend.md` + `conditional/frontend-react.md` (`http` wrapper, `@/src/components/ui` barrel), and `conditional/testing.md`.
- **Do not change:** `.agents/docs/kliq/**`, `.agents/rules/**`, `.agents/specs/kliq/T00001/`–`T00004/`, `backend/database/migrations/2026_10_29_110200_create_messages_table.php`, `backend/app/Models/Message.php`, `backend/app/Queries/Messaging/GetMessagesQuery.php`, `backend/app/Handlers/Messaging/SendMessageHandler.php`, `backend/routes/channels.php`, and `webapp/app/echo.ts` (`touched-files.md` §4).
- **Known pitfalls:**
  - `messages.conversation_id` was created as non-nullable in `T00003` (`2026_10_29_110200_create_messages_table.php`); the new alter migration `2026_10_30_100300_alter_messages_for_channels_table.php` must make `conversation_id` nullable so channel messages (`conversation_id = null`, `channel_id = <id>`) can be inserted without modifying `T00003`'s migration file.
  - Do not call `communityApi` inside `HomePage` when `activeNav !== 'communities'`; keep community API calls inside `CommunitiesView` so existing `HomePage.test.tsx` tests are unaffected.
- **Config / environment:** None — uses existing database and cache configuration.
- **Deployment / rollback:** Run `php artisan migrate` in `backend/` to apply the 4 migrations; rollback with `php artisan migrate:rollback --step=4`.
- **Review findings:** N/A — not yet reviewed.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | Any authenticated active user can create a community in this slice without a platform-level feature flag toggle | If an admin toggle is required later, `CommunityPolicy::create` will check a settings key in a future admin ticket | Unconfirmed (`context.md` §6) |
| A-02 | Supported `visibility` values in this slice are `'public'` and `'private'` (DB Spec B §9.23), and joining a `'private'` community directly via `/join` is forbidden (`403`) until invitations/approvals are added in `T00006+` | If `invite_only` is added later, the validation rule `in:public,private` will be extended | Unconfirmed (`context.md` §5, §6) |
| A-03 | Creating a community automatically provisions a default `#general` text channel (`position = 0`) inside the same transaction (SRS §3.5.8 line 132, §4.14 line 16) | If communities without default channels were desired, the default channel insert in `CreateCommunityHandler` would be removed | Unconfirmed (`context.md` §6) |
| A-04 | `GET /api/v1/communities` returns all `public` communities plus the caller's joined `private` communities, annotated with `is_member` and `my_role`, so the web client can display both "Joined Communities" and "Discover Public Communities" from one endpoint | A separate discovery endpoint could be split out in a later search/discovery ticket if needed | Unconfirmed (`context.md` §6) |
| A-05 | Live WebSocket delivery of channel messages is deferred to a later ticket (`T00006+`) as stated in `context.md` §1 and `touched-files.md` §4; channel messaging in `T00005` operates over REST | When realtime channel delivery is scheduled, a `ChannelMessageSent` broadcast event and `channel.{channelId}` Echo subscription will be added | Confirmed by `context.md` §1 and `touched-files.md` §4 |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Follow DB Spec B (§9.23–§9.27) for `communities` (`owner_id`, `visibility` `public\|private`, `status`), `community_members` (`role` `owner\|member`, `status`, `joined_at`), and `channels` (`community_id`, `name`, `slug`, `type`, `description`, `created_by`, `position`) | DB Spec A (`avatar_file_id`, `banner_file_id` before media storage exists) | DB Spec B matches the `messages.channel_id` column already created in `T00003` and avoids dead foreign keys to unbuilt media tables |
| D-02 | Add `2026_10_30_100300_alter_messages_for_channels_table.php` to make `messages.conversation_id` nullable and attach the `channels` foreign key and composite indexes on `messages.channel_id` | Editing `T00003`'s `2026_10_29_110200_create_messages_table.php` or creating a separate `channel_messages` table | `touched-files.md` §4 forbids modifying `T00003`'s migration file, and SRS §6.19 / DB Spec B §9.27 require reusing `messages` via `channel_id` |
| D-03 | Load `backend/routes/api/community.php` from `backend/routes/api.php` via a single `Route::group([], base_path('routes/api/community.php'))` line inside the `v1` authenticated group so it defines both `communities` and `channels/{channel}/messages` prefixes | Adding multiple loader blocks in `backend/routes/api.php` | Respects `touched-files.md` §4 ("the `routes/api.php` orchestrator beyond one loader line") while matching the exact SRS URL paths |
| D-04 | Enforce authorization through `CommunityPolicy`, `ChannelPolicy`, and `EnsureCommunityMembershipAction` throwing `ApiException('This action is unauthorized.', 'FORBIDDEN', 403)` | Inline controller checks without policies | Satisfies SRS Security Spec §11.13 (`SEC:442`), `touched-files.md` §2, and `T00001`'s `ApiResponse` error envelope |
| D-05 | Mount `CommunitiesView` as a view mode (`activeNav === 'communities'`) in `HomePage` backed by `/communities` routes in `home.routes.tsx`, with all community API/state self-contained in `webapp/src/module/community/` | A separate top-level layout outside `HomePage` | Preserves Kliq's unified 3-column workspace shell while keeping `HomePage` tests isolated from community API calls |

### Open Questions

None.

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-10-30 | Initial | Created specification | — | All |

