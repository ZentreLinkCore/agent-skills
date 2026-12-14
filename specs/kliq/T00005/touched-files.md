# Touched Files — Community & Text Channel Basics

| Field | Value |
| --- | --- |
| Ticket | T00005 (kliq) |
| Context Run | v1 — 2026-10-26 |

## 1. Modify

None. No Kliq code exists.

## 2. Create (candidate)

Paths follow the QueueMic-style `backend/` + `webapp/` layout and the kit's Laravel rules (`conditional/backend.md` §1, §4); the repo location is unconfirmed (context.md §6).

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `backend/database/migrations/*_create_communities_table.php`, `*_create_community_members_table.php`, `*_create_channels_table.php` | no Kliq code exists | `grep -c -i kliq graphify-out/graph.json` → 0; `find /Users/macbookpro/Desktop/app/projects -maxdepth 5 -iname '*kliq*'` outside `.agents/docs` and `.agents/specs/kliq` → no match |
| `backend/app/Models/Community.php`, `CommunityMember.php`, `Channel.php` (+ factories in `backend/database/factories/`) | no Kliq code exists | same search |
| `backend/routes/api/community.php` (loaded from the orchestrator inside `auth:sanctum`) | no Kliq code exists | same search |
| `backend/app/Http/Controllers/Community/CommunityController.php`, `CommunityMembershipController.php`, `ChannelController.php`, `ChannelMessageController.php` | no Kliq code exists | same search |
| `backend/app/Http/Requests/` (`StoreCommunityRequest`, `StoreChannelRequest`, `StoreChannelMessageRequest`) | no Kliq code exists | same search |
| `backend/app/Queries/Community/` (list and get community, list channels) | no Kliq code exists | same search |
| `backend/app/Handlers/Community/` (create community, join, create channel) | no Kliq code exists | same search |
| `backend/app/Actions/Community/` (one membership and role check shared by the channel endpoints) | no Kliq code exists | same search |
| `backend/app/Policies/CommunityPolicy.php`, `ChannelPolicy.php` | SEC:442 requires Laravel policies; none exist | same search |
| `webapp/src/module/community/` (`api/community.api.ts`, `pages/`, `components/`, `hooks/`) | no Kliq code exists; layout adapted from `conditional/frontend-react.md` §2, unconfirmed | same search |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `.agents/workspace/guides/kliq/Functional Requirements/3.5 Communities and Channels.md:7-135` | creation, membership, roles, channel types, access and messaging requirements | the slice's source of truth; cut off at line 137 |
| `.agents/workspace/guides/kliq/System Architecture/4.14 Community Architectur.md:5-30` | community → members, roles, channels hierarchy; community permissions separate from system ones | defines the structure the slice creates |
| `.agents/workspace/guides/kliq/API Specification/API SPECIFICATION.md:686-744, 766-788, 810-824, 1338-1356, 1409-1459` | community, membership, channel and channel-message endpoints; error format; authorization; pagination | the endpoints and cross-cutting rules the slice implements |
| `.agents/workspace/guides/kliq/Database Design and ERD Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md:337-355, 519-638` | `messages`, `communities`, `community_members`, `channels`, `channel_members` (spec A) | one of two table definitions to reconcile |
| `.agents/workspace/guides/kliq/Database Design and Entity-Relationship Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md:404-429, 672-818, 2073-2099` | same tables plus channel-message reuse and the communities ERD (spec B) | the other table definition; the only one that links channels to `messages` |
| `.agents/workspace/guides/kliq/Security Architecture and Threat Model/SECURITY ARCHITECTURE AND THREAT MODEL.md:417-442` | community role and permission matrix | the authorization the policies must enforce |
| `.agents/rules/conditional/backend.md` §1, §2, §4; `testing.md:11-43` | Query / Handler / Action layout, route and controller layout, test placement | how the kit lays out the candidates above |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `.agents/workspace/guides/kliq/**` | the SRS is the read-only source of truth |
| this SubHRMS repo's `app/`, `resources/`, `routes/`, `database/` | a different product; Kliq has no code here |
| `.agents/rules/**` | kit rules; the kit gaps for Kliq are T00001's question |
| `.agents/specs/kliq/T00001/` … `T00004/` | other tickets' context maps |
| the `messages` migration, model and send/list message path | owned by T00003; this slice reuses them and agrees the `channel_id` shape with T00003 |
| Sanctum setup, the `routes/api.php` orchestrator beyond one loader line, the user model, the API error shape | owned by T00001 |
| broadcasting config, the Echo client, the channel-auth endpoint | owned by T00004 |
| custom roles, announcement and private channels, invitations, moderation, update and delete endpoints, leave and remove-member | later tickets; the slice stays at owner and member, text channels |
| mobile and desktop clients | deferred; web first (SCOPE:55) |
| `vendor/`, `node_modules/` | generated or vendored code |

## 5. Tests

None exist (no Kliq code). New tests belong where `conditional/testing.md:17-43` puts them; the SRS names PHPUnit and Laravel HTTP tests for the backend and Vitest + React Testing Library for the frontend (TEST:1779-1788).

| Path | Status | Covers |
| --- | --- | --- |
| `backend/tests/Feature/Community/CommunityTest.php` | new | create, list, get and join endpoints; validation; owner, member and non-member authorization |
| `backend/tests/Feature/Community/ChannelTest.php`, `ChannelMessageTest.php` | new | channel creation by the owner only; messages visible only to members; cursor pagination |
| `backend/tests/Feature/Community/CommunitiesSchemaTest.php` | new | `communities`, `community_members` and `channels` tables, columns and indexes exist |
| `webapp/src/module/community/**/*.test.tsx` | new (the web app has no runner yet; the kit sets up Vitest + Testing Library, `testing.md:52`) | pages and hooks: loading, error, empty and data states; role-based visibility |
