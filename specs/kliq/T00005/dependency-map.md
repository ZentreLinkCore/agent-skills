# Dependency Map — Community & Text Channel Basics

| Field | Value |
| --- | --- |
| Ticket | T00005 (kliq) |
| Context Run | v1 — 2026-10-26 |

## 1. Chains

Chains as defined in the SRS (aliases as in context.md §2); no code exists yet.

```mermaid
flowchart LR
  web["web client: community and channel pages"] --> comm["/api/v1/communities"] --> cm[("communities + community_members")]
  web --> join["POST /communities/{community}/join"] --> cm
  web --> chl["/communities/{community}/channels"] --> ch[("channels")]
  web --> cmsg["/channels/{channel}/messages"] --> msg[("messages.channel_id")]
  cm --> ch --> msg
  msg -.-> rt["realtime provider (T00004, boundary)"]
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| web client | `GET\|POST /api/v1/communities`, `GET /api/v1/communities/{community}` | calls | API:688-714 |
| `POST /api/v1/communities` | `communities`, `community_members` (creator becomes owner) | writes | FR35:19, DBA:519-587, DBB:672-737 |
| `POST /api/v1/communities/{community}/join` | `community_members` | adds a membership row | API:734-738, FR35:32 |
| `GET\|POST /api/v1/communities/{community}/channels` | `channels` (`community_id`) | reads and writes | API:768-778, DBA:591-619, DBB:741-769 |
| `communities` | `channels` | 1:N | DBB:2073-2099 |
| `GET\|POST /api/v1/channels/{channel}/messages` | `messages` (`channel_id`) | reuses the messaging path | API:812-822, DBB:404-429, 795-818 |
| channel messages endpoint | community membership and role check | authorizes before returning content | API:824, FR35:89-101, SEC:417-442 |
| `messages` | realtime provider | live delivery, channel undefined (boundary) | FR35:119, RT:179-215 |

## 3. Callers That Must Keep Working

None found. No Kliq code exists. T00003 owns the `messages` table and message path this slice reuses, and T00004 owns the broadcasting this slice would use for live delivery; later community tickets (roles, channel types, invitations, moderation) will build on this slice's `communities`, `community_members` and `channels`.
