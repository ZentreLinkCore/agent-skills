# Dependency Map — Realtime Delivery Foundation

| Field | Value |
| --- | --- |
| Ticket | T00004 (kliq) |
| Context Run | v1 — 2026-10-26 |

## 1. Chains

Chains as defined in the SRS; no code exists yet.

```mermaid
flowchart LR
  sender["Sender web client"] --> post["POST /api/v1/conversations/{conversation}/messages"]
  post --> messages[("messages")]
  messages -->|"after commit"| event["MessageSent (message.sent)"]
  event --> layer["Broadcasting layer"] --> provider["Pusher / Reverb"] --> channel["private-conversation.{conversationId}"]
  channel --> receiver["Member web clients (Echo)"]
  receiver -.->|"subscribe"| auth["Channel authorization (routes/channels.php)"]
  auth --> members[("conversation_members")]
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| Sender web client | POST /api/v1/conversations/{conversation}/messages | calls | `Realtime Communication and Event Specification/REALTIME COMMUNICATION AND EVENT SPECIFICATION.md:301`, `API Specification/API SPECIFICATION.md:493` |
| POST …/messages | messages table | saves before any broadcast | `REALTIME…:309,325`, `System Architecture/4.24 API and Realtime Relationship.md:43-46` |
| messages commit | MessageSent | dispatches after commit | `REALTIME…:325`, DB spec A `Database Design and ERD Specification/…SPECIFICATION.md:1321-1323`, DB spec B `Database Design and Entity-Relationship Specification/…SPECIFICATION.md:1537-1539` |
| MessageSent | Broadcasting layer | broadcasts via selected provider | `REALTIME…:121-129`, `System Architecture/4.12 Realtime Provider Strategy.md:7-20` |
| Broadcasting layer | Pusher / Reverb | selects one provider (no dual broadcast) | `4.12…:26-33`, `REALTIME…:1115-1119` |
| Pusher / Reverb | private-conversation.{conversationId} | publishes to | `REALTIME…:179-191,315-318` |
| Member web clients | Channel authorization | subscribe triggers backend check | `REALTIME…:262-289`, `Security Architecture and Threat Model/SECURITY ARCHITECTURE AND THREAT MODEL.md:489-506` |
| Channel authorization | conversation_members | verifies membership | `REALTIME…:205,287`, DB spec A `:303-327`, DB spec B `:343-367` |
| Channel authorization | routes/channels.php | configured separately from API routes | `API…:1694-1697,1720` |

## 3. Callers That Must Keep Working

None found — no Kliq code exists. T00003's message-send path will carry the dispatch call, and the typing, presence, read-state, community and Jam tickets will consume this slice's channel authorization and Echo client.
