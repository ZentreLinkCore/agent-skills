# Dependency Map — Direct Messaging Basics (1:1, text only, request/response)

| Field | Value |
| --- | --- |
| Ticket | T00003 (kliq) |
| Context Run | v1 — 2026-10-26 |

## 1. Chains

Chains as defined in the SRS; no code exists yet. Evidence paths are relative to `.agents/workspace/guides/kliq/` and use the short forms of `context.md` §2.

```mermaid
flowchart LR
  client["React client"] --> createConv["POST /api/v1/conversations"]
  client --> send["POST /api/v1/conversations/{conversation}/messages"]
  client --> list["GET /api/v1/conversations/{conversation}/messages?cursor="]
  createConv --> api["Laravel API: authenticate, authorize, validate, transaction"]
  send --> api
  list --> api
  api --> convs[("conversations")]
  api --> members[("conversation_members")]
  api --> msgs[("messages")]
  msgs -->|sender_id| users[("users: T00001 / T00002")]
  msgs -.->|after commit: T00004| evt["MessageSent / message.sent"]
  evt -.-> chan["private-conversation.{conversationId}"]
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| React client | `POST /api/v1/conversations` | calls to start a direct conversation | API:374-384 |
| `POST /api/v1/conversations` | `conversations`, `conversation_members` | writes both in one transaction | DB-B:1504-1512 |
| `conversation_members` | `users` / `conversations` | many-to-many link | DB-A:321-331, DB-B:362-368 |
| React client | `POST /api/v1/conversations/{conversation}/messages` | calls to send a text message | API:493-503 |
| `POST …/messages` | Laravel API steps | authenticate, authorize, validate, store, commit | Arch/4.13 Messaging Architecture.md:18-22 |
| Laravel API | `conversation_members` | membership check before send or read | FR/3.3 Messaging.md:259-260, API:1409-1432 |
| Laravel API | `messages` | stores the message | DB-A:342-355, DB-B:411-425 |
| `messages.sender_id` | `users` | references the sender | DB-A:362 |
| `messages.conversation_id` | `conversations` | belongs to the conversation | DB-A:364 |
| React client | `GET …/messages?cursor=` | reads history by cursor | API:473-485, DB-A:1197 |
| `GET …/messages` | `messages(conversation_id, created_at)` | ordered by the composite index | DB-B:1460 |
| committed message | `MessageSent` | event raised after commit (T00004's side) | Arch/4.13 Messaging Architecture.md:22-25, RT:312 |
| `MessageSent` | `private-conversation.{conversationId}` | broadcast as `message.sent` | RT:184,318,334 |

## 3. Callers That Must Keep Working

None found. No Kliq code exists; T00004 will consume the persisted message and raise `MessageSent` after commit, T00005 may reuse the message path for channels (DB-B:797-806), and T00001 / T00002 supply the `users` this slice references.
