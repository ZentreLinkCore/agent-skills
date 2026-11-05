# Task Tracker — Character Select Redesign (Figma 35:21)

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00017 (shaiya-mobile) |
| Feature | Character Select Redesign (Figma 35:21) |
| Branch | `T00017` |
| Spec | [spec.md](./spec.md) — version 1.1, status Draft |
| Plan | [plan.md](./plan.md) — revision 2, status Draft |
| Last Updated | 2026-11-04 by `/webkit-specify` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-11-04 | Spec v1.0 Draft · plan rev 1, 10 tasks (Draft: Q-01 blocks TASK-09) |
| Implement | plan.md | 2026-11-04 | 2/12 tasks (TASK-11 side panel, TASK-12 cards on the empty slots; on the T00005 working tree) |
| Verify | verify.md | — | — |
| Code review | code-review.md | — | — |
| Design review | design-review.md | — | — |
| Fix | — | — | — |

**Done:** 2/12 tasks · 0/0 required findings fixed

**Next step:** `/webkit-implement T00017`, after plan §9 steps 1 and 2: commit T00005's refactor, then order this ticket after T00015 or before it. TASK-09 waits on Q-01.

---

## 2. Plan Tasks

### Preparation

- [ ] TASK-01 — Add the CharacterPreview layer and its render texture

### Backend

None.

### Frontend Integration

- [ ] TASK-02 — CharacterDaisPreview component
- [ ] TASK-03 — Author the dais: preview rig and display
- [ ] TASK-04 — Five-slot roster column
- [ ] TASK-05 — Currency bar and name panel
- [ ] TASK-06 — Stats panel
- [ ] TASK-07 — Action row, Back and status line
- [ ] TASK-08 — Roster behaviour: empty account, Enter Realm state, stats and preview visibility
- [ ] TASK-09 — Swap in the text-free art — BLOCKED (Q-01)
- [x] TASK-11 — Owner-built side panel: labels, one-template empty slots, kill-rank badge (rev 2)
- [x] TASK-12 — Character cards on the empty slots; old roster parts out; Back top-right (rev 2)

### Validation

- [ ] TASK-10 — Full suites and visual comparison with Figma

---

## 3. Findings to Fix

None yet.

**Optional, not scheduled:** None

---

## 4. Waiting On

- ~~Owner decision on the scene-level removals~~ — resolved 2026-11-04 by D-14 (TASK-12).
- Q-01 — the designer exports text-free art from Figma `7x7zBTJiNFpHGxcWyUWStE`: currency bar `48:4`, name panel `48:2`, class cards `68:2` – `68:7`, one neutral roster card, and stats panel `86:26`. Blocks TASK-09 (FR-09, AC-21)
- A-01 / plan §9 step 1 — T00005's editor-first refactor and the T00016 fix are uncommitted on branch `T00005`. Commit them before TASK-01
- Plan §9 step 2 — T00015 edits the same prefabs and `CharacterSelectScreen.cs`. Build the two tickets one after the other, never as parallel branches
- A-02 — 5 slots per realm follows the design; T00007 Q-05 is still open on the server's real limit
- Plan §9 step 4 — close the Unity Editor before each implement run (batch-mode tests need the project lock)
- Spec Status Draft — the ticket owner approves it once Q-01 is answered
- Related: T00018 (faction selection) lands after this ticket and wires Change Faction
- Related: T00007's creation and deletion now start from this ticket's Create and Delete buttons (T00007 spec v1.1, D-02). Until T00007 lands, both buttons stay disabled (FR-06)

---

## 5. Activity Log

- 2026-11-04 · owner-built side panel wired, on the T00005 working tree at the owner's request · **Spec v1.1 (Major: D-11 – D-13), plan rev 2, TASK-11 done.**
  - **Panel:** `CharacterSidePanel` is a 437-wide aligned column. TP / DP / Name / Title are bound in `SelectCharacter`.
  - **Empty slots:** one card, cloned to five.
  - **Rank badge:** the kill-rank insignia from data.sah (`grade2.png`, thresholds from `KillStatus.SData`), hidden until kills are known.
  - **Also:** CharacterSelect ticked in the build list.
  - **Tests:** EditMode 278/279; the one failure is the owner's four scene removals (§4). PlayMode: the four known failures plus one new, fixed and re-run 7/7.
- 2026-11-04 · `/webkit-specify` (stakeholder request: "sa character selection himoa daw siya ingon ani" + Figma `35:21`) · Allocated **T00017**: the disk's highest ticket is T00016, above the ROADMAP's reservations (up to T00014). Created spec v1.0 and plan rev 1 (10 tasks, 17 files); no context map.
  - **Owner decisions** (four, by question):
    - Back and the status line are kept and restyled (D-01).
    - The design's Create and Delete buttons replace T00007's entry points (D-02); T00007 is moved to spec v1.1 / plan rev 2.
    - Art with sample values painted in waits for text-free exports (D-03, Q-01).
    - The dais shows the selected character's 3D model (D-04).
  - **D-05:** Back sits top-right instead of the requested top-left, because the 48 dp five-slot column fills the left side.
  - **D-10:** the dais component is `CharacterDaisPreview`, because `origin/T00007` already has a different `CharacterPreviewStage` at the same path.
  - **Status:** Q-01 keeps the plan Draft and blocks TASK-09 only. Spec Draft, plan Draft.
- 2026-11-04 · `/webkit-specify` (T00018 faction selection) · Spec Minor note: T00018 wires Change Faction after this ticket (§4, AC-14 wording, §14). Plan unaffected · spec Draft
