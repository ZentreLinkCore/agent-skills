# Dependency Map — Account Registration & Login (token auth) + the /api/v1 base

| Field | Value |
| --- | --- |
| Ticket | T00001 (kliq) |
| Context Run | v1 — 2026-10-26 |

## 1. Chains

Chains as defined in the SRS; no code exists yet. Evidence aliases (`API`, `SEC`, `DB-A`, `DB-B`, `FR-3.1`, `FR-3.2`, `ARCH-4.7`) are defined in context.md §2; paths are relative to `.agents/workspace/guides/kliq/`.

```mermaid
flowchart LR
  client["React web client"] --> register["POST /api/v1/auth/register"]
  client --> login["POST /api/v1/auth/login"]
  client --> logout["POST /api/v1/auth/logout"]
  client --> me["GET /api/v1/auth/user"]
  register --> api["Laravel API: validate, hash"] --> users[("users")]
  api -.-> profiles[("profiles, T00002")]
  login --> status["account status check"] --> sanctum["Sanctum session or token"]
  logout --> sanctum
  me --> sanctum
  sanctum -.-> sessions[("sessions / user_sessions")]
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| React web client | `POST /api/v1/auth/login` | calls | `ARCH-4.7:9-26` |
| React web client | `POST /api/v1/auth/register` | calls | `API:170-189` |
| `POST /api/v1/auth/register` | `users` | validates and inserts (hashed password) | `FR-3.1:9-16`, `SEC:196-214`, `DB-A:169-188`, `DB-B:173-192` |
| `POST /api/v1/auth/register` | `profiles` | creates the initial profile (SRS says so; owner is T00002) | `FR-3.1:15`, `FR-3.2:7`, `DB-A:209-238`, `DB-B:231-256` |
| `POST /api/v1/auth/login` | account status check | verifies status before granting access | `SEC:175-190`, `SEC:218-247` |
| account status check | Sanctum session or token | issues on success | `ARCH-4.7:22,28`, `FR-3.1:26` |
| `POST /api/v1/auth/logout` | Sanctum session or token | invalidates the current one | `API:225-231`, `FR-3.1:37-39` |
| `GET /api/v1/auth/user` | Sanctum session or token | requires authentication, returns the account | `API:235-241`, `FR-3.1:47-48` |
| Sanctum session or token | `sessions` / `user_sessions` | optional per-device tracking | `DB-A:139`, `DB-B:288-310`, `SEC:271-291` |
| every protected `/api/v1/*` route | authentication | rejects unauthenticated requests | `API:132`, `FR-3.14:102` |

## 3. Callers That Must Keep Working

None found. No Kliq code exists, so there are no callers yet. Downstream consumers of this slice's contract: T00002 (profile endpoints need the authenticated user), T00003 and T00005 (every protected endpoint inherits the auth, the `/api/v1` prefix, and the response and error shape), T00004 (private-channel authorization reuses the same authentication, `FR-3.14:94-100`).
