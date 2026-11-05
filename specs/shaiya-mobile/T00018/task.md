# Task Tracker — Faction Selection (Alliance of Light / Union of Fury)

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00018 (shaiya-mobile) |
| Feature | Faction Selection (Alliance of Light / Union of Fury) |
| Branch | `T00018` |
| Spec | [spec.md](./spec.md) — version 1.0, status Draft |
| Plan | [plan.md](./plan.md) — revision 1, status Draft |
| Last Updated | 2026-11-04 by `/webkit-specify` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-11-04 | Spec v1.0 Draft · plan rev 1, 11 tasks (Draft: Q-01 blocks TASK-10) |
| Implement | plan.md | — | 0/11 tasks |
| Verify | verify.md | — | — |
| Code review | code-review.md | — | — |
| Design review | design-review.md | — | — |
| Fix | — | — | — |

**Done:** 0/11 tasks · 0/0 required findings fixed

**Next step:** `/webkit-implement T00018`, after plan §9 step 1 (T00017, and T00015 in the chosen order, landed first). TASK-10 waits on Q-01.

---

## 2. Plan Tasks

### Preparation

- [ ] TASK-01 — Register the four faction opcodes as data

### Backend (network layer)

- [ ] TASK-02 — Faction packet structs
- [ ] TASK-03 — `FakeShaiyaServer` faction branches
- [ ] TASK-04 — `GameClient` faction lookup and change
- [ ] TASK-05 — `EmbeddedDemoServer` faction branches and new demo accounts

### Frontend Integration

- [ ] TASK-06 — `FactionSelectionView` and its prefab
- [ ] TASK-07 — Route server entry through the faction lookup
- [ ] TASK-08 — Change Faction and the faction on the roster
- [ ] TASK-09 — Cross-check the routing with T00017's roster states
- [ ] TASK-10 — Swap in the emblem art — BLOCKED (Q-01)

### Validation

- [ ] TASK-11 — Full suites and manual checks

---

## 3. Findings to Fix

None yet.

**Optional, not scheduled:** None

---

## 4. Waiting On

- Q-01 — the designer provides the Alliance of Light and Union of Fury emblems (transparent, ≥ 512 × 512, no text), and optionally a Figma frame for "Choose your faction". Blocks TASK-10 (AC-23)
- Q-02 — real opcode values and layout of the server's faction exchange, and whether `Country` 0 = Light, 1 = Fury. Live-server use only; does not block (D-06)
- Q-03 — whether `ps_game.exe` refuses a faction change while characters exist. Does not block (D-01)
- A-01 / plan §9 step 1 — T00017 lands first (and T00015, in the order chosen for those two); this ticket branches from the last one
- Plan §9 step 2 — close the Unity Editor before each implement run
- Spec Status Draft — the ticket owner approves it once Q-01 is answered
- Related: T00007 spec v1.2 removes its faction step and reads `GameClient.AccountFaction` (its plan rev 3, TASK-20), so T00007's creation work lands after this ticket

---

## 5. Activity Log

- 2026-11-04 · `/webkit-specify` (stakeholder request: faction selection AOL / UOF after server selection for a new account) · Allocated **T00018** (disk max T00017). Created spec v1.0 and plan rev 1 (11 tasks, 19 files); no context map.
  - **Server evidence**, read-only from the local `shaiya-mssql` container: one faction per account per server in `PS_GameData.dbo.UserMaxGrow.Country`, read by `usp_Read_User_MaxGrow_R` and inserted or updated by `usp_Save_Char_Country_E`.
  - **Owner decisions** (three, by question):
    - the panel shows on the first visit only, and Change Faction reopens it while the account has 0 characters (D-01);
    - T00007's creation drops its faction step (D-02);
    - build now in Character Select's style, with the emblems to come later (D-03).
  - **Cross-ticket:** T00007 moved to spec v1.2 / plan rev 3; T00017 got a Minor note on Change Faction.
  - **Status:** spec Draft, plan Draft (Q-01 blocks TASK-10).
