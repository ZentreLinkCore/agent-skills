# Implementation Plan — Community & Text Channel Basics

## Metadata

| Field | Value |
| --- | --- |
| Project Name | kliq |
| Ticket Number | T00005 |
| Feature Name | Community & Text Channel Basics |
| Specification | `.agents/specs/kliq/T00005/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 1 |
| Created Date | 2026-10-30 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `kliq` — resolved via `.agents/specs/kliq/T00005/context.md` and the `backend/` (Laravel 13) + `webapp/` (React 19) repositories |
| Backend | Laravel `^13.17` (PHP `^8.3`), Sanctum `^4.0`; folders: `backend/app/Models/`, `backend/app/Policies/`, `backend/app/Actions/Community/`, `backend/app/Queries/Community/`, `backend/app/Handlers/Community/`, `backend/app/Http/Controllers/Community/`, `backend/app/Http/Requests/Community/` |
| Frontend | React `^19.3.1` + `react-router-dom` `^7.18.4` + Tailwind CSS `^4.3.3` + TypeScript `~6.0.3` + Vite `^8.3.4`; module folder: `webapp/src/module/community/` (`.ts` / `.tsx`) |
| HTTP client | `@/app/axios/http` (`webapp/app/axios/http.ts`) — returns the already-unwrapped response body (`ApiResponse<T>`) |
| State | React local component state and callbacks inside `webapp/src/module/community/components/CommunitiesView.tsx` |
| Database conventions | Real foreign keys (`foreignId()->constrained()->cascadeOnDelete()`), `<singular_parent>_id` relationship columns (`owner_id`, `community_id`, `user_id`, `channel_id`), soft deletes via `SoftDeletes` (`deleted_at`) on `communities`, `channels`, and `messages` |
| Design system | `@/src/components/ui` barrel (`Button`, `Input`, `Alert`, `Modal`) |
| Reference implementation | Backend: `backend/app/Http/Controllers/Messaging/MessageController.php`, `backend/app/Queries/Messaging/GetMessagesQuery.php`, `backend/app/Handlers/Messaging/SendMessageHandler.php` · Frontend: `webapp/src/module/messaging/api/messaging.api.ts`, `webapp/src/module/home/pages/HomePage.tsx` |
| Checks | Backend: `php -l` on changed PHP files, `cd backend && php artisan route:list --path=api/v1` · Frontend: `cd webapp && npm run typecheck` (`tsc -b`), `cd webapp && npm run lint` · build: `node .agents/scripts/check-changed.mjs` (changed files only; never the full `npm run build`, per testing.md) |
| Tests | Backend: `cd backend && php artisan test` (Unit in `tests/Unit/`, Feature/Schema in `tests/Feature/` extending `Tests\Feature\DisposableDatabaseTestCase` against a `*_test` database) · Frontend: `cd webapp && npm test` (`vitest run`) |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| `Message` model & `messages` table | `context.md v1` + `backend/app/Models/Message.php`, `backend/database/migrations/2026_10_29_110200_create_messages_table.php` | `Message` already has `channel_id` in `$fillable`, `sender()`, and `parentMessage()`; `messages` table has `channel_id` column but non-null `conversation_id` and no `channels` FK | REUSE `Message` model unchanged; EXTEND `messages` schema via new migration `2026_10_30_100300_alter_messages_for_channels_table.php` |
| `ApiResponse` & `ApiException` | `backend/app/Http/Responses/ApiResponse.php`, `backend/app/Exceptions/ApiException.php` | Standardized JSON success/error envelope | REUSE across all Community controllers, queries, handlers, and policies |
| `Query` & `Handler` base classes | `backend/app/Queries/Query.php`, `backend/app/Handlers/Handler.php` | Abstract base classes exist; `backend/app/Actions/Action.php` does not exist yet | REUSE `Query` and `Handler`; CREATE `backend/app/Actions/Action.php` base class |
| `communities`, `community_members`, `channels` migrations & models | `context.md v1` + `find backend/app/Models backend/database/migrations -iname '*communit*' -o -iname '*channel*'` | NONE | CREATE 3 migrations, 3 models (`Community`, `CommunityMember`, `Channel`), and 3 factories (`CommunityFactory`, `CommunityMemberFactory`, `ChannelFactory`) |
| `CommunityPolicy` & `ChannelPolicy` | `context.md v1` + `find backend/app/Policies` | NONE | CREATE `CommunityPolicy` and `ChannelPolicy` + `EnsureCommunityMembershipAction` |
| Community Queries & Handlers | `context.md v1` + `find backend/app/Queries backend/app/Handlers -iname '*communit*' -o -iname '*channel*'` | NONE | CREATE 4 Queries (`GetCommunitiesQuery`, `GetCommunityDetailQuery`, `GetChannelsQuery`, `GetChannelMessagesQuery`) and 4 Handlers (`CreateCommunityHandler`, `JoinCommunityHandler`, `CreateChannelHandler`, `SendChannelMessageHandler`) |
| Community Controllers, FormRequests, & Routes | `context.md v1` + `find backend/app/Http backend/routes -iname '*communit*' -o -iname '*channel*'` | NONE | CREATE 4 Controllers, 3 FormRequests, and `backend/routes/api/community.php`; EXTEND `backend/routes/api.php` with 1 loader line |
| Frontend UI primitives (`Modal`, `Button`, `Input`, `Alert`) | `webapp/src/components/ui/index.ts` | `Button`, `Input`, `Alert`, `Modal` exported from `@/src/components/ui` | REUSE in `CommunitiesView`, `CreateCommunityModal`, and `CreateChannelModal` |
| Frontend `community` module | `context.md v1` + `find webapp/src/module -maxdepth 2` | `auth`, `home`, `messaging`, `profile` exist; no `community` folder | CREATE `webapp/src/module/community/` (`types.ts`, `api/community.api.ts`, `components/CreateCommunityModal.tsx`, `components/CreateChannelModal.tsx`, `components/CommunitiesView.tsx`) |
| Frontend `HomePage` & `home.routes.tsx` | `webapp/src/module/home/pages/HomePage.tsx`, `webapp/src/module/home/route/home.routes.tsx`, `webapp/src/module/home/types.ts` | `HomePage` hosts the left rail and center views | EXTEND `types.ts`, `home.routes.tsx`, and `HomePage.tsx` to add `'communities'` nav item and `/communities` routes |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `backend/app/Actions/Action.php` **(new)** | Create | TASK-01 | NFR-04 |
| 2 | `webapp/src/module/community/types.ts` **(new)** | Create | TASK-01 | FR-06, NFR-04 |
| 3 | `backend/database/migrations/2026_10_30_100000_create_communities_table.php` **(new)** | Create | TASK-02 | FR-01, FR-02, NFR-02 |
| 4 | `backend/database/migrations/2026_10_30_100100_create_community_members_table.php` **(new)** | Create | TASK-02 | FR-01, FR-03, NFR-05 |
| 5 | `backend/database/migrations/2026_10_30_100200_create_channels_table.php` **(new)** | Create | TASK-02 | FR-01, FR-04, NFR-02 |
| 6 | `backend/database/migrations/2026_10_30_100300_alter_messages_for_channels_table.php` **(new)** | Create | TASK-02 | FR-05, NFR-02, D-02 |
| 7 | `backend/tests/Feature/Community/CommunitiesSchemaTest.php` **(new)** | Create | TASK-02 | AC-01, AC-08, AC-10 |
| 8 | `backend/app/Models/Community.php` **(new)** | Create | TASK-03 | FR-01, FR-02, FR-03 |
| 9 | `backend/app/Models/CommunityMember.php` **(new)** | Create | TASK-03 | FR-01, FR-03 |
| 10 | `backend/app/Models/Channel.php` **(new)** | Create | TASK-03 | FR-04, FR-05 |
| 11 | `backend/database/factories/CommunityFactory.php` **(new)** | Create | TASK-03 | FR-01, FR-02 |
| 12 | `backend/database/factories/CommunityMemberFactory.php` **(new)** | Create | TASK-03 | FR-03 |
| 13 | `backend/database/factories/ChannelFactory.php` **(new)** | Create | TASK-03 | FR-04 |
| 14 | `backend/tests/Unit/Community/CommunityModelsTest.php` **(new)** | Create | TASK-03 | AC-01, AC-08, AC-10 |
| 15 | `backend/app/Actions/Community/EnsureCommunityMembershipAction.php` **(new)** | Create | TASK-04 | FR-02, FR-03, FR-04, FR-05, NFR-01 |
| 16 | `backend/app/Policies/CommunityPolicy.php` **(new)** | Create | TASK-04 | FR-02, FR-03, FR-04, NFR-01, D-04 |
| 17 | `backend/app/Policies/ChannelPolicy.php` **(new)** | Create | TASK-04 | FR-05, NFR-01, D-04 |
| 18 | `backend/app/Http/Requests/Community/StoreCommunityRequest.php` **(new)** | Create | TASK-05 | FR-01, AC-11 |
| 19 | `backend/app/Queries/Community/GetCommunitiesQuery.php` **(new)** | Create | TASK-05 | FR-02, AC-03 |
| 20 | `backend/app/Queries/Community/GetCommunityDetailQuery.php` **(new)** | Create | TASK-05 | FR-02, AC-04, AC-05, AC-12 |
| 21 | `backend/app/Handlers/Community/CreateCommunityHandler.php` **(new)** | Create | TASK-05 | FR-01, AC-01, AC-02 |
| 22 | `backend/app/Handlers/Community/JoinCommunityHandler.php` **(new)** | Create | TASK-05 | FR-03, AC-06, AC-07, AC-13 |
| 23 | `backend/app/Http/Controllers/Community/CommunityController.php` **(new)** | Create | TASK-05 | FR-01, FR-02 |
| 24 | `backend/app/Http/Controllers/Community/CommunityMembershipController.php` **(new)** | Create | TASK-05 | FR-03 |
| 25 | `backend/app/Http/Requests/Community/StoreChannelRequest.php` **(new)** | Create | TASK-06 | FR-04, AC-14 |
| 26 | `backend/app/Queries/Community/GetChannelsQuery.php` **(new)** | Create | TASK-06 | FR-04, AC-09 |
| 27 | `backend/app/Handlers/Community/CreateChannelHandler.php` **(new)** | Create | TASK-06 | FR-04, AC-08, AC-09, AC-14 |
| 28 | `backend/app/Http/Controllers/Community/ChannelController.php` **(new)** | Create | TASK-06 | FR-04 |
| 29 | `backend/app/Http/Requests/Community/StoreChannelMessageRequest.php` **(new)** | Create | TASK-07 | FR-05, AC-17 |
| 30 | `backend/app/Queries/Community/GetChannelMessagesQuery.php` **(new)** | Create | TASK-07 | FR-05, AC-15, AC-16 |
| 31 | `backend/app/Handlers/Community/SendChannelMessageHandler.php` **(new)** | Create | TASK-07 | FR-05, AC-10, AC-15, AC-17 |
| 32 | `backend/app/Http/Controllers/Community/ChannelMessageController.php` **(new)** | Create | TASK-07 | FR-05 |
| 33 | `backend/routes/api/community.php` **(new)** | Create | TASK-08 | FR-01, FR-02, FR-03, FR-04, FR-05, D-03 |
| 34 | `backend/routes/api.php` | Modify | TASK-08 | FR-01, FR-02, FR-03, FR-04, FR-05, D-03 |
| 35 | `backend/tests/Feature/Community/CommunityTest.php` **(new)** | Create | TASK-05, TASK-08 | AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-11, AC-12, AC-13 |
| 36 | `backend/tests/Feature/Community/ChannelTest.php` **(new)** | Create | TASK-06, TASK-08 | AC-08, AC-09, AC-14 |
| 37 | `backend/tests/Feature/Community/ChannelMessageTest.php` **(new)** | Create | TASK-07, TASK-08 | AC-10, AC-15, AC-16, AC-17 |
| 38 | `webapp/src/module/community/api/community.api.ts` **(new)** | Create | TASK-09 | FR-06, AC-18, AC-19 |
| 39 | `webapp/test/community/community.api.test.ts` **(new)** | Create | TASK-09 | AC-18, AC-19 |
| 40 | `webapp/src/module/community/components/CreateCommunityModal.tsx` **(new)** | Create | TASK-10 | FR-06, AC-18 |
| 41 | `webapp/src/module/community/components/CreateChannelModal.tsx` **(new)** | Create | TASK-10 | FR-06, AC-18 |
| 42 | `webapp/src/module/community/components/CommunitiesView.tsx` **(new)** | Create | TASK-11 | FR-06, AC-18, AC-19 |
| 43 | `webapp/src/module/home/types.ts` | Modify | TASK-12 | FR-06, D-05 |
| 44 | `webapp/src/module/home/route/home.routes.tsx` | Modify | TASK-12 | FR-06, D-05 |
| 45 | `webapp/src/module/home/pages/HomePage.tsx` | Modify | TASK-12 | FR-06, AC-18, AC-19, D-05 |
| 46 | `webapp/test/community/CommunitiesView.test.tsx` **(new)** | Create | TASK-10, TASK-11, TASK-12 | AC-18, AC-19 |

---

## 4. Phase 1 — Preparation

- **Goal:** Establish the base `App\Actions\Action` class on the backend and the TypeScript contract interfaces for communities, channels, and channel messages on the frontend.
- **Exit check:** `php -l backend/app/Actions/Action.php` and `cd webapp && npm run typecheck` exit `0`.

- [x] **TASK-01 — Create base `Action` class and frontend community TypeScript interfaces**
  - **Files:** `backend/app/Actions/Action.php` **(new)** (Create), `webapp/src/module/community/types.ts` **(new)** (Create)
  - **Change:** Define `abstract class Action {}` under `namespace App\Actions;`. In `webapp/src/module/community/types.ts`, define `CommunityVisibility` (`'public' | 'private'`), `CommunityRole` (`'owner' | 'member'`), `CommunitySummary`, `CommunityChannel`, `CommunityDetail`, `ChannelMessage`, `PaginatedChannelMessages`, `CreateCommunityPayload`, and `CreateChannelPayload` matching spec §8 contracts.
  - **Test:** None — abstract base class and TypeScript type declarations only; verified by `php -l` and `tsc -b`.
  - **Covers:** FR-06, NFR-04
  - **Depends on:** None
  - **Done when:** `php -l backend/app/Actions/Action.php` and `cd webapp && npm run typecheck` pass with 0 errors.

---

## 5. Phase 2 — Backend

- **Goal:** Implement migrations, models, factories, policies, action, queries, handlers, form requests, controllers, routes, and backend unit/feature/schema tests for all 8 endpoints.
- **Exit check:** `cd backend && php artisan route:list --path=api/v1` lists all 8 routes; `php -l` passes on all backend files; all unit, schema, and feature tests under `tests/Unit/Community` and `tests/Feature/Community` pass (or are verified against a disposable `*_test` database).

- [x] **TASK-02 — Create migrations for `communities`, `community_members`, `channels`, and `messages` channel FK alteration**
  - **Files:** `backend/database/migrations/2026_10_30_100000_create_communities_table.php` **(new)** (Create), `backend/database/migrations/2026_10_30_100100_create_community_members_table.php` **(new)** (Create), `backend/database/migrations/2026_10_30_100200_create_channels_table.php` **(new)** (Create), `backend/database/migrations/2026_10_30_100300_alter_messages_for_channels_table.php` **(new)** (Create), `backend/tests/Feature/Community/CommunitiesSchemaTest.php` **(new)** (Create)
  - **Change:** Implement the 4 migrations exactly as specified in spec §8 Database (Fields and Migrations tables). Add `CommunitiesSchemaTest` asserting columns, foreign keys, unique constraints, and composite indexes across `communities`, `community_members`, `channels`, and `messages`.
  - **Test:** `backend/tests/Feature/Community/CommunitiesSchemaTest.php` — asserts `Schema::hasTable`, `Schema::hasColumns`, and `Schema::getIndexes` for `communities`, `community_members`, `channels`, and `messages`.
  - **Covers:** FR-01, FR-02, FR-03, FR-04, FR-05, NFR-02, NFR-05, AC-01, AC-08, AC-10, D-01, D-02
  - **Depends on:** TASK-01
  - **Done when:** All 4 migrations and `CommunitiesSchemaTest.php` pass `php -l` and `CommunitiesSchemaTest` passes.

- [x] **TASK-03 — Create `Community`, `CommunityMember`, and `Channel` models and factories**
  - **Files:** `backend/app/Models/Community.php` **(new)** (Create), `backend/app/Models/CommunityMember.php` **(new)** (Create), `backend/app/Models/Channel.php` **(new)** (Create), `backend/database/factories/CommunityFactory.php` **(new)** (Create), `backend/database/factories/CommunityMemberFactory.php` **(new)** (Create), `backend/database/factories/ChannelFactory.php` **(new)** (Create), `backend/tests/Unit/Community/CommunityModelsTest.php` **(new)** (Create)
  - **Change:** Implement `Community` (`VISIBILITY_PUBLIC = 'public'`, `VISIBILITY_PRIVATE = 'private'`, `STATUS_ACTIVE = 'active'`, `SoftDeletes`, `owner()`, `members()`, `channels()`), `CommunityMember` (`ROLE_OWNER = 'owner'`, `ROLE_MEMBER = 'member'`, `STATUS_ACTIVE = 'active'`, `casts(): ['joined_at' => 'datetime']`, `community()`, `user()`), and `Channel` (`TYPE_TEXT = 'text'`, `SoftDeletes`, `community()`, `creator()`, `messages()`), plus their factories.
  - **Test:** `backend/tests/Unit/Community/CommunityModelsTest.php` — asserts `$fillable`, constants, casts, `SoftDeletes`, and relation return types (`BelongsTo`, `HasMany`) on `Community`, `CommunityMember`, and `Channel` without database access.
  - **Covers:** FR-01, FR-02, FR-03, FR-04, FR-05, AC-01, AC-08, AC-10
  - **Depends on:** TASK-02
  - **Done when:** `php artisan test --testsuite=Unit --filter=CommunityModelsTest` passes.

- [x] **TASK-04 — Create `EnsureCommunityMembershipAction`, `CommunityPolicy`, and `ChannelPolicy`**
  - **Files:** `backend/app/Actions/Community/EnsureCommunityMembershipAction.php` **(new)** (Create), `backend/app/Policies/CommunityPolicy.php` **(new)** (Create), `backend/app/Policies/ChannelPolicy.php` **(new)** (Create)
  - **Change:** Implement `EnsureCommunityMembershipAction::execute(User $user, Community $community, ?string $requiredRole = null): CommunityMember` (queries active `CommunityMember` for `($community->id, $user->id)`; throws `ApiException('This action is unauthorized.', 'FORBIDDEN', 403)` when missing or when `$requiredRole !== null && $member->role !== $requiredRole`). Implement `CommunityPolicy` (`view`, `join`, `viewChannels`, `createChannel`) and `ChannelPolicy` (`view`, `sendMessage`) delegating membership checks to `EnsureCommunityMembershipAction`.
  - **Test:** `backend/tests/Unit/Community/CommunityModelsTest.php` — add unit assertions verifying `CommunityPolicy` and `ChannelPolicy` method signatures and `EnsureCommunityMembershipAction` inheritance from `App\Actions\Action` (full DB policy behavior exercised in `CommunityTest`, `ChannelTest`, and `ChannelMessageTest`).
  - **Covers:** FR-02, FR-03, FR-04, FR-05, NFR-01, AC-05, AC-07, AC-09, AC-15, D-04
  - **Depends on:** TASK-03
  - **Done when:** `php -l` and `php artisan test --testsuite=Unit --filter=CommunityModelsTest` pass.

- [x] **TASK-05 — Implement Community create, list, show, and join Queries, Handlers, FormRequest, and Controllers**
  - **Files:** `backend/app/Http/Requests/Community/StoreCommunityRequest.php` **(new)** (Create), `backend/app/Queries/Community/GetCommunitiesQuery.php` **(new)** (Create), `backend/app/Queries/Community/GetCommunityDetailQuery.php` **(new)** (Create), `backend/app/Handlers/Community/CreateCommunityHandler.php` **(new)** (Create), `backend/app/Handlers/Community/JoinCommunityHandler.php` **(new)** (Create), `backend/app/Http/Controllers/Community/CommunityController.php` **(new)** (Create), `backend/app/Http/Controllers/Community/CommunityMembershipController.php` **(new)** (Create), `backend/tests/Feature/Community/CommunityTest.php` **(new)** (Create)
  - **Change:** Implement `StoreCommunityRequest` (`name`, `description`, `visibility`), `GetCommunitiesQuery::execute(User $user)`, `GetCommunityDetailQuery::execute(User $user, int $communityId)`, `CreateCommunityHandler::execute(User $user, array $data)` (atomic `Community` + `owner` `CommunityMember` + default `#general` `Channel`, unique slug generation), `JoinCommunityHandler::execute(User $user, int $communityId)` (policy check + idempotent membership creation), `CommunityController` (`index`, `store`, `show`), and `CommunityMembershipController` (`join`).
  - **Test:** `backend/tests/Feature/Community/CommunityTest.php` — asserts AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-11, AC-12, and AC-13.
  - **Covers:** FR-01, FR-02, FR-03, NFR-01, NFR-02, NFR-05, AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-11, AC-12, AC-13
  - **Depends on:** TASK-04
  - **Done when:** All classes and `CommunityTest.php` pass `php -l` (and pass feature tests once routes are registered in TASK-08).

- [x] **TASK-06 — Implement Channel list and create Query, Handler, FormRequest, and Controller**
  - **Files:** `backend/app/Http/Requests/Community/StoreChannelRequest.php` **(new)** (Create), `backend/app/Queries/Community/GetChannelsQuery.php` **(new)** (Create), `backend/app/Handlers/Community/CreateChannelHandler.php` **(new)** (Create), `backend/app/Http/Controllers/Community/ChannelController.php` **(new)** (Create), `backend/tests/Feature/Community/ChannelTest.php` **(new)** (Create)
  - **Change:** Implement `StoreChannelRequest` (`name`, `type`, `description`), `GetChannelsQuery::execute(User $user, int $communityId)` (authorizes active membership via `CommunityPolicy::viewChannels`, returns channels ordered by `position` asc, `id` asc), `CreateChannelHandler::execute(User $user, int $communityId, array $data)` (authorizes `owner` role via `CommunityPolicy::createChannel`, validates slug uniqueness per community, assigns next `position`), and `ChannelController` (`index`, `store`).
  - **Test:** `backend/tests/Feature/Community/ChannelTest.php` — asserts AC-08, AC-09, and AC-14 (owner creates channel, member and non-member get `403`, duplicate slug or non-`text` type gets `422`).
  - **Covers:** FR-04, NFR-01, AC-08, AC-09, AC-14
  - **Depends on:** TASK-05
  - **Done when:** All classes and `ChannelTest.php` pass `php -l` (and pass feature tests once routes are registered in TASK-08).

- [x] **TASK-07 — Implement Channel Message list and send Query, Handler, FormRequest, and Controller**
  - **Files:** `backend/app/Http/Requests/Community/StoreChannelMessageRequest.php` **(new)** (Create), `backend/app/Queries/Community/GetChannelMessagesQuery.php` **(new)** (Create), `backend/app/Handlers/Community/SendChannelMessageHandler.php` **(new)** (Create), `backend/app/Http/Controllers/Community/ChannelMessageController.php` **(new)** (Create), `backend/tests/Feature/Community/ChannelMessageTest.php` **(new)** (Create)
  - **Change:** Implement `StoreChannelMessageRequest` (`type`, `content`, `parent_message_id` scoped to `channel_id`, `metadata`), `GetChannelMessagesQuery::execute(User $user, int $channelId, int $limit = 50, ?string $cursor = null)` (authorizes via `ChannelPolicy::view`, cursor-paginates `Message::where('channel_id', $channelId)` with `['sender.profile', 'parentMessage.sender.profile']`), `SendChannelMessageHandler::execute(User $user, int $channelId, array $data, ?string $idempotencyKey = null)` (authorizes via `ChannelPolicy::sendMessage`, strips HTML tags, enforces 24h `Idempotency-Key` cache, creates `Message` with `conversation_id = null` and `channel_id = $channel->id`), and `ChannelMessageController` (`index`, `store`).
  - **Test:** `backend/tests/Feature/Community/ChannelMessageTest.php` — asserts AC-10, AC-15, AC-16, and AC-17.
  - **Covers:** FR-05, NFR-01, NFR-02, NFR-03, NFR-05, AC-10, AC-15, AC-16, AC-17
  - **Depends on:** TASK-06
  - **Done when:** All classes and `ChannelMessageTest.php` pass `php -l` (and pass feature tests once routes are registered in TASK-08).

- [x] **TASK-08 — Register Community and Channel routes in `backend/routes/api/community.php` and `backend/routes/api.php`**
  - **Files:** `backend/routes/api/community.php` **(new)** (Create), `backend/routes/api.php` (Modify)
  - **Change:** Create `backend/routes/api/community.php` defining the `communities` prefix group (`GET /`, `POST /`, `GET /{community}`, `POST /{community}/join`, `GET /{community}/channels`, `POST /{community}/channels`) and the `channels` prefix group (`GET /{channel}/messages`, `POST /{channel}/messages` with `->middleware('throttle:30,1')`). Add a single loader line `Route::group([], base_path('routes/api/community.php'));` inside the authenticated `v1` group in `backend/routes/api.php`.
  - **Test:** `backend/tests/Feature/Community/CommunityTest.php`, `backend/tests/Feature/Community/ChannelTest.php`, `backend/tests/Feature/Community/ChannelMessageTest.php` — exercises all 8 routes end-to-end.
  - **Covers:** FR-01, FR-02, FR-03, FR-04, FR-05, NFR-01, AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10, AC-11, AC-12, AC-13, AC-14, AC-15, AC-16, AC-17, D-03
  - **Depends on:** TASK-05, TASK-06, TASK-07
  - **Done when:** `cd backend && php artisan route:list --path=api/v1` lists all 8 community/channel routes and `CommunityTest`, `ChannelTest`, `ChannelMessageTest`, and `CommunitiesSchemaTest` pass.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** Build the `webapp/src/module/community/` API layer, modals, and `CommunitiesView` component, and wire `/communities` routes and navigation into `HomePage`.
- **Exit check:** `cd webapp && npm test`, `cd webapp && npm run typecheck`, `cd webapp && npm run lint`, and `node .agents/scripts/check-changed.mjs` pass.

- [x] **TASK-09 — Create `community.api.ts` service and unit tests**
  - **Files:** `webapp/src/module/community/api/community.api.ts` **(new)** (Create), `webapp/test/community/community.api.test.ts` **(new)** (Create)
  - **Change:** Implement `communityApi` using `http` from `@/app/axios/http` with `listCommunities()`, `createCommunity(payload)`, `getCommunity(communityId)`, `joinCommunity(communityId)`, `listChannels(communityId)`, `createChannel(communityId, payload)`, `listChannelMessages(channelId, limit, cursor)`, and `sendChannelMessage(channelId, content, idempotencyKey, parentMessageId, metadata)`.
  - **Test:** `webapp/test/community/community.api.test.ts` — mocks `@/app/axios/http` and asserts method, URL, payload, `Idempotency-Key` header, and `ApiResponse` unwrapping for all 8 functions.
  - **Covers:** FR-06, NFR-04, AC-18, AC-19
  - **Depends on:** TASK-01, TASK-08
  - **Done when:** `cd webapp && npm test -- test/community/community.api.test.ts` passes.

- [x] **TASK-10 — Create `CreateCommunityModal` and `CreateChannelModal` components**
  - **Files:** `webapp/src/module/community/components/CreateCommunityModal.tsx` **(new)** (Create), `webapp/src/module/community/components/CreateChannelModal.tsx` **(new)** (Create), `webapp/test/community/CommunitiesView.test.tsx` **(new)** (Create)
  - **Change:** Build `CreateCommunityModal` (fields: `name`, `description`, `visibility` select `'public' | 'private'`, validation/API error `Alert`, submit loading state) and `CreateChannelModal` (fields: `name`, `description`, submits `type: 'text'`, validation/API error `Alert`, submit loading state) using `Modal`, `Input`, `Button`, and `Alert` from `@/src/components/ui`.
  - **Test:** `webapp/test/community/CommunitiesView.test.tsx` — asserts modal rendering, form submission, and error handling for both modals.
  - **Covers:** FR-06, AC-18
  - **Depends on:** TASK-09
  - **Done when:** Both modal components compile cleanly under `tsc -b` and pass modal unit tests in `CommunitiesView.test.tsx`.

- [x] **TASK-11 — Create `CommunitiesView` component**
  - **Files:** `webapp/src/module/community/components/CommunitiesView.tsx` **(new)** (Create), `webapp/test/community/CommunitiesView.test.tsx` (Modify)
  - **Change:** Implement `CommunitiesView` with:
    1. Communities sidebar section listing Joined Communities (`is_member === true`, showing `owner` or `member` badge) and Discover Public Communities (`is_member === false`, with **Join** button) plus **New Community** button.
    2. Selected community's text channels list (`#channel-name`), showing **+ Add Channel** button only when `activeCommunity.my_role === 'owner'`.
    3. Channel message feed and composer with loading, empty, error, **Load older messages** (`next_cursor`), and message submission states.
  - **Test:** `webapp/test/community/CommunitiesView.test.tsx` — asserts loading, empty, error, and data states; community creation; public community join; owner vs member visibility of **+ Add Channel**; channel creation; and listing/sending channel messages.
  - **Covers:** FR-06, AC-18, AC-19
  - **Depends on:** TASK-10
  - **Done when:** `cd webapp && npm test -- test/community/CommunitiesView.test.tsx` passes.

- [x] **TASK-12 — Integrate `CommunitiesView` and `/communities` routes into `HomePage`, `home.routes.tsx`, and `types.ts`**
  - **Files:** `webapp/src/module/home/types.ts` (Modify), `webapp/src/module/home/route/home.routes.tsx` (Modify), `webapp/src/module/home/pages/HomePage.tsx` (Modify), `webapp/test/community/CommunitiesView.test.tsx` (Modify)
  - **Change:** Add `'communities'` to `HomeNav` in `webapp/src/module/home/types.ts`. Add `'/communities'`, `'/communities/:communityId'`, and `'/communities/:communityId/channels/:channelId'` to `homeRoutePaths` in `webapp/src/module/home/route/home.routes.tsx`. In `HomePage.tsx`, parse `/communities` in `parseRoute`, map `'communities'` to `'/communities'` in `navigateToNav`, add a **Communities** button in the left navigation rail, and render `<CommunitiesView />` in `<main>` when `activeNav === 'communities'`.
  - **Test:** `webapp/test/community/CommunitiesView.test.tsx` — asserts navigating to `/communities` renders `CommunitiesView` inside `HomePage` while existing `webapp/test/home/HomePage.test.tsx` and `webapp/test/routes/routes.test.tsx` continue to pass.
  - **Covers:** FR-06, AC-18, AC-19, D-05
  - **Depends on:** TASK-11
  - **Done when:** `cd webapp && npm test` and `cd webapp && npm run typecheck` pass across all test suites.

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised (§8) and the project's checks pass. The per-task tests already exist (each task's Test line); this phase runs the full backend and frontend suites, static analysis, and changed-file build check together.
- **Exit check:** All backend and frontend tests, `php -l`, `npm run typecheck`, `npm run lint`, and `node .agents/scripts/check-changed.mjs` pass.

- [x] **TASK-13 — Run full backend and frontend verification suites and changed-files build check**
  - **Files:** None — validation run across all created/modified files
  - **Change:** Execute backend unit, schema, and feature tests (`php artisan test`), PHP syntax lint (`php -l`), route verification (`php artisan route:list --path=api/v1`), frontend Vitest suite (`npm test`), TypeScript check (`npm run typecheck`), ESLint (`npm run lint`), and changed-files Vite build check (`node .agents/scripts/check-changed.mjs`).
  - **Covers:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10, AC-11, AC-12, AC-13, AC-14, AC-15, AC-16, AC-17, AC-18, AC-19
  - **Depends on:** TASK-08, TASK-12
  - **Done when:** All backend and frontend test suites, linters, typecheck, and `check-changed.mjs` exit `0`.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | `cd backend && php artisan test --filter=CommunityTest` | TASK-05, TASK-08 |
| AC-02 | Automated | `cd backend && php artisan test --filter=CommunityTest` | TASK-05, TASK-08 |
| AC-03 | Automated | `cd backend && php artisan test --filter=CommunityTest` | TASK-05, TASK-08 |
| AC-04 | Automated | `cd backend && php artisan test --filter=CommunityTest` | TASK-05, TASK-08 |
| AC-05 | Automated | `cd backend && php artisan test --filter=CommunityTest` | TASK-05, TASK-08 |
| AC-06 | Automated | `cd backend && php artisan test --filter=CommunityTest` | TASK-05, TASK-08 |
| AC-07 | Automated | `cd backend && php artisan test --filter=CommunityTest` | TASK-05, TASK-08 |
| AC-08 | Automated | `cd backend && php artisan test --filter=ChannelTest` | TASK-06, TASK-08 |
| AC-09 | Automated | `cd backend && php artisan test --filter=ChannelTest` | TASK-06, TASK-08 |
| AC-10 | Automated | `cd backend && php artisan test --filter=ChannelMessageTest` | TASK-07, TASK-08 |
| AC-11 | Automated | `cd backend && php artisan test --filter=CommunityTest` | TASK-05, TASK-08 |
| AC-12 | Automated | `cd backend && php artisan test --filter=CommunityTest` | TASK-05, TASK-08 |
| AC-13 | Automated | `cd backend && php artisan test --filter=CommunityTest` | TASK-05, TASK-08 |
| AC-14 | Automated | `cd backend && php artisan test --filter=ChannelTest` | TASK-06, TASK-08 |
| AC-15 | Automated | `cd backend && php artisan test --filter=ChannelMessageTest` | TASK-07, TASK-08 |
| AC-16 | Automated | `cd backend && php artisan test --filter=ChannelMessageTest` | TASK-07, TASK-08 |
| AC-17 | Automated | `cd backend && php artisan test --filter=ChannelMessageTest` | TASK-07, TASK-08 |
| AC-18 | Automated | `cd webapp && npm test -- test/community` | TASK-09, TASK-10, TASK-11, TASK-12 |
| AC-19 | Automated | `cd webapp && npm test -- test/community` | TASK-09, TASK-11, TASK-12 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `cd backend && php artisan migrate` | After TASK-02 (to apply the 4 community and channel migrations to the local development database) | `cd backend && php artisan migrate:rollback --step=4` |

---

## 10. Plan Change Log

> - **Spec Minor change** that affects the plan: edit the affected tasks in place, bump **Plan Revision**, add a row. **Based on Spec Version** is unchanged.
> - **Spec Major change**: bring the plan to the new version, set **Based on Spec Version** to it, bump **Plan Revision**, add a row.
> - **Plan-only correction** (wrong path, missing task, wrong order; the spec is right): edit in place, bump **Plan Revision**, add a row.
> - A task already ticked `[x]` is never edited or unticked. A change to finished work is a new task appended to its phase.

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-30 | 1.0 | Created plan | All |

