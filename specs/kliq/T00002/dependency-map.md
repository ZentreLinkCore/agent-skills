# Dependency Map — User Profile Basics

| Field | Value |
| --- | --- |
| Ticket | T00002 (kliq) |
| Context Run | v1 — 2026-10-26 |

## 1. Chains

Chains as defined in the SRS; no code exists yet.

```mermaid
flowchart LR
  reg["POST /api/v1/auth/register (T00001)"] -->|auto-creates| profiles[("profiles")]
  edit["web: edit own profile"] --> patch["PATCH /api/v1/profile"] --> svc["application/domain service"] --> profiles
  svc --> uname[("users.username")]
  edit --> avatar["POST /api/v1/profile/avatar"] --> files[("files")] --> store["object storage"]
  profiles -. avatar_file_id .-> files
  view["web: public profile"] --> get["GET /api/v1/users/{user}"] --> pub["public profile response"] --> profiles
  pub --> uname
  msg["messages (T00003)"] -->|sender identity| profiles
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `POST /api/v1/auth/register` | `profiles` row | profile auto-created after registration | `Functional Requirements/3.2 User Profile Management.md:7`; `API Specification/API SPECIFICATION.md:173` |
| web client | `PATCH /api/v1/profile` | calls to update the own profile | `API Specification/API SPECIFICATION.md:283-296` |
| `PATCH /api/v1/profile` | application/domain service | controller validates, service holds the logic | `API Specification/API SPECIFICATION.md:1724-1739` |
| profile update | `profiles` | writes `display_name`, `bio`, `status_message` | `API Specification/API SPECIFICATION.md:289-296`; `Database Design and ERD Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md:213-224` |
| profile update | `users.username` | username change where supported | `Functional Requirements/3.2 User Profile Management.md:28`; spec A `:179,195` |
| `POST /api/v1/profile/avatar` | `files` | upload stores file metadata | `API Specification/API SPECIFICATION.md:300-306`; spec A `:883-903` |
| `profiles.avatar_file_id` | `files` | avatar reference | spec A `:220`; `Database Design and Entity-Relationship Specification/DATABASE DESIGN AND ENTITY-RELATIONSHIP SPECIFICATION.md:244` (spec B) |
| `files` | object storage | binary kept outside PostgreSQL | spec A `:905-917` |
| `profiles.user_id` | `users.id` | foreign key, 1:1 | spec B `:1298-1307`; spec A `:226-234` |
| `GET /api/v1/users/{user}` | public profile response | returns id, username, display_name, avatar_url, status only | `API Specification/API SPECIFICATION.md:273-279,1771-1781` |
| public profile response | `profiles` + `users` | reads presentation data from the profile, handle from the user | spec A `:236-238` |
| `messages` (T00003) | `profiles` | sender profile read through the user relationship, not copied | spec A `:77`; spec B `:1571-1573` |

## 3. Callers That Must Keep Working

None found. No Kliq code exists. T00003 (message sender identity) and T00005 (community member lists) will consume the public profile shape and the `profiles` table.
