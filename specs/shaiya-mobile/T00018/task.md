# Task Tracker — Faction Selection (Alliance of Light / Union of Fury)

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00018 (shaiya-mobile) |
| Feature | Faction Selection (Alliance of Light / Union of Fury) |
| Branch | `T00018` |
| Spec | [spec.md](./spec.md) — version 1.1, status Approved |
| Plan | [plan.md](./plan.md) — revision 3, status In Progress |
| Last Updated | 2026-11-06 by `/webkit-specify` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-11-06 | Spec v1.1 Approved (Minor: dev server, D-15) · plan rev 3, 13 tasks (TASK-14 added) |
| Implement | plan.md | 2026-11-06 | 8/11 tasks · EditMode 438/438, PlayMode 149/149 (ArtPipeline excluded) · 0.9.0 |
| Verify | verify.md | — | — |
| Code review | code-review.md | — | — |
| Design review | design-review.md | — | — |
| Fix | — | — | — |

**Done:** 8/13 tasks · 0/0 required findings fixed

**Next step:** `/webkit-implement T00018` — run the suites for TASK-12 / TASK-13 (their assertions are written, the Unity Editor is closed), build TASK-14 (the dev server); TASK-05 and TASK-11 then close on MT-01, MT-02 and MT-04.

---

## 2. Plan Tasks

### Preparation

- [x] TASK-01 — Register the four faction opcodes as data
- [ ] TASK-12 — Opcode values 781 – 784 (spec v1.1)

### Backend (network layer)

- [x] TASK-02 — Faction packet structs
- [x] TASK-03 — `FakeShaiyaServer` faction branches
- [x] TASK-04 — `GameClient` faction lookup and change
- [ ] TASK-05 — `EmbeddedDemoServer` faction branches and new demo accounts
- [ ] TASK-14 — `dev_server.py` faction branches (spec FR-08, D-15)

### Frontend Integration

- [x] TASK-06 — `FactionSelectionView` and its prefab
- [x] TASK-07 — Route server entry through the faction lookup
- [x] TASK-08 — Change Faction and the faction on the roster
- [x] TASK-09 — Cross-check the routing with T00017's roster states
- [ ] ~~TASK-10 — Swap in the emblem art — BLOCKED (Q-01)~~ — retired in plan rev 2 (spec D-11)
- [ ] TASK-13 — The faction step on the owner's mockup, with the original client's behaviour (spec v1.1)

### Validation

- [ ] TASK-11 — Full suites and manual checks

---

## 3. Findings to Fix

None yet.

**Optional, not scheduled:** None

---

## 4. Waiting On

- ~~Q-01~~ — answered by the owner's mockup `TA_2D_FactionSelect_2DVisual.jpg` (spec D-11); TASK-10 retired in plan rev 2
- MT-01 / MT-02 — the owner walks them in the Editor (Play Mode from `Login.unity`, `normal1` then `admin1`; `normal2`), with `dev_server.py` stopped. They close TASK-05 and TASK-11
- MT-04 (plan §9 step 7) — after TASK-14: `SHAIYA_DB_CONTAINER=shaiya-mssql python3 tools/DevServer/dev_server.py` from `shaiya-mobile/`, then `admin1` and a database account with no characters
- Q-02 — real opcode values and layout of the server's faction exchange, and whether `Country` 0 = Light, 1 = Fury. Live-server use only; does not block (D-06)
- Q-03 — whether `ps_game.exe` refuses a faction change while characters exist. Does not block (D-01)
- Q-04 — where the roster shows the account's faction now that T00017 removed the information panel. Does not block; the profiles carry it (FR-06)
- A-01 / plan §9 step 1 — resolved: T00017 merged (PR #10); owner chose T00018 before T00015, branched from `main` @ `688b19f`
- Plan §9 step 2 — close the Unity Editor before each implement run
- Plan §9 step 4 — T00007 lands after this ticket and moves its opcodes off 775 – 784
- Related: T00007 spec v1.2 removes its faction step and reads `GameClient.AccountFaction` (its plan rev 3, TASK-20), so T00007's creation work lands after this ticket

---

## 5. Activity Log

- 2026-11-06 · `/webkit-specify T00018` · Spec v1.1 **Minor**: the dev server answers the faction exchange (lookup from `UserMaxGrow`, change held in memory, D-15, owner decision); AC-26 – AC-28, EC-13, EC-14, MT-04 added; A-02 backed by local data (`admin1`: `Country` 0, Human / Elf only). Plan rev 3: TASK-14 added, TASK-11 edited (13 tasks) · spec Approved, plan In Progress
- 2026-11-06 · `/webkit-specify T00018` · Spec v1.0 → **v1.1 (Major)**: the owner's mockup and the original client's behaviour (D-11 – D-14), opcodes 781 – 784 (D-06), FR-06 on the profiles; Q-01 answered, Q-04 opened; AC-23 retired, AC-24, AC-25, EC-11, EC-12 added. Plan rev 2: TASK-10 retired, TASK-11 edited, TASK-12 and TASK-13 added (12 tasks); the implement run's drift recorded in plan §10 · spec Approved, plan In Progress
- 2026-11-06 · `/webkit-implement T00018` · Branch `T00018` from `main` @ `688b19f`; 8/11 tasks (TASK-01 – TASK-04, TASK-06 – TASK-09). Owner decisions mid-run: build on the Draft spec; branch ahead of T00015; opcodes 781 – 784 (779 / 780 are T00017's SetNameColor); the faction screen from the mockup `TA_2D_FactionSelect_2DVisual.jpg` with the original client's Country-screen behaviour (sysmsg 5124 on an empty OK, sysmsg 10098 before Change Faction). EditMode 438/438 and PlayMode 149/149 with ArtPipeline excluded; version 0.9.0 (Android code 9). TASK-05 and TASK-11 wait on MT-01 / MT-02; TASK-10 superseded · plan In Progress
- 2026-11-04 · `/webkit-specify` (stakeholder request: faction selection AOL / UOF after server selection for a new account) · Allocated **T00018** (disk max T00017). Created spec v1.0 and plan rev 1 (11 tasks, 19 files); no context map.
  - **Server evidence**, read-only from the local `shaiya-mssql` container: one faction per account per server in `PS_GameData.dbo.UserMaxGrow.Country`, read by `usp_Read_User_MaxGrow_R` and inserted or updated by `usp_Save_Char_Country_E`.
  - **Owner decisions** (three, by question):
    - the panel shows on the first visit only, and Change Faction reopens it while the account has 0 characters (D-01);
    - T00007's creation drops its faction step (D-02);
    - build now in Character Select's style, with the emblems to come later (D-03).
  - **Cross-ticket:** T00007 moved to spec v1.2 / plan rev 3; T00017 got a Minor note on Change Faction.
  - **Status:** spec Draft, plan Draft (Q-01 blocks TASK-10).
