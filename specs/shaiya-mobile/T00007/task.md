# Task Tracker — Character Creation & Deletion

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00007 (shaiya-mobile) |
| Feature | Character Creation & Deletion |
| Branch | `T00007` |
| Spec | [spec.md](./spec.md) — version 1.3, status Draft |
| Plan | [plan.md](./plan.md) — revision 4, status In Progress |
| Last Updated | 2026-11-06 by `/webkit-specify` (v1.3 Major: popup Create, gender, dais preview, server ids; T00018 first) |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-11-06 | Spec v1.3 Draft (Major: D-14 dais preview, D-15 popup Create, D-16 gender, D-17 server ids; Q-03 answered) · plan rev 4, 24 tasks |
| Implement | plan.md | 2026-11-02 | 15/24 tasks (revs 2 – 4 added TASK-17 – TASK-24; TASK-15's suites re-run after them) |
| Verify | verify.md | — | — |
| Code review | code-review.md | — | — |
| Design review | design-review.md | — | — |
| Fix | — | — | — |

**Done:** 15/24 tasks · 0/0 required findings fixed

**Next step:** `/webkit-implement T00018`

- **Then:** merge T00018 into `main`, run plan §9 step 0 (merge `main` into `T00007`), and run `/webkit-implement T00007` for TASK-17 – TASK-24, then TASK-15, then `/webkit-verify T00007`.

---

## 2. Plan Tasks

### Preparation

- [x] TASK-01 — Register the four new opcodes as data
- [x] TASK-02 — Add the character options resource
- [x] TASK-03 — Load and validate the character options
- [ ] TASK-21 — Options on the server's ids, with genders (rev 4)

### Backend (network layer)

- [x] TASK-04 — Create and delete packet structs
- [x] TASK-05 — `GameClient` create and delete methods
- [x] TASK-06 — `FakeShaiyaServer` create and delete branches
- [x] TASK-07 — `EmbeddedDemoServer` branches and the creation scene name
- [ ] TASK-22 — Sex in the create contract (rev 4)

### Frontend Integration (screens)

- [x] TASK-08 — Character preview stage
- [x] TASK-09 — Creation screen layout and option state machine
- [x] TASK-10 — Name validation, Create submit and result mapping
- [x] TASK-11 — Creation scene and build settings
- [x] TASK-12 — Create entry points on the select screen
- [x] TASK-13 — Delete affordance and typed confirmation
- [ ] TASK-17 — Port the creation screen to authored prefabs (rev 2)
- [ ] TASK-18 — Delete confirmation as a Popup variant (rev 2)
- [ ] TASK-19 — Wire the action row's Create and Delete, and the empty-roster popup's two buttons (rev 2, rev 4)
- [ ] TASK-20 — Creation starts at race from the account's faction (rev 3) — waits on T00018 (A-08)
- [ ] TASK-23 — The creation preview on the dais (rev 4)
- [ ] TASK-24 — Gender row and the request's Sex (rev 4)

### Validation

- [x] TASK-14 — End-to-end create and delete flow tests
- [ ] TASK-15 — Full suite run and the manual visual gate
- [x] TASK-16 — Version bump and changelog

---

## 3. Findings to Fix

None yet.

**Optional, not scheduled:** None

---

## 4. Waiting On

- **T00018 first (owner, 2026-11-06).** `GameClient.AccountFaction` comes from T00018 (spec v1.0 Draft, 0/11 tasks), and creation offers only that faction's races (D-13). Next: `/webkit-implement T00018`.
- **Plan §9 step 0 (rev 4).** T00005 and T00017 are merged into `main` (PRs #8 – #10, 0.8.0). After T00018 lands, merge `main` into `T00007`: conflicts per plan §9. Until then the branch builds its UI with `ScreenUi`, which T00005's refactor removed, so it does not compile on the new base. Blocks TASK-17 – TASK-24.
- ~~A-07 — T00017 authors the action row's Create and Delete~~ — confirmed 2026-11-06: merged (PR #10).
- A-08 — T00018 provides `GameClient.AccountFaction`; TASK-20 reads it.
- **T00017 cross-ticket effect (D-15).** The empty-roster popup's primary becomes Create Character, and Back to Servers moves to its secondary. TASK-19 updates T00017's `ScreenPrefabRuntimeTests` empty-roster test, so T00017 AC-19 reads "secondary" from then on.
- **Version.** `main` is 0.8.0. This ticket's next implement run recomputes to 0.9.0, or the next free minor after T00018. TASK-16's 0.7.0 is superseded.
- **Context map stale.** `touched-files.md` still lists `Assets/Editor/AssetPipeline/**` as Do NOT touch; D-14 extends `CharacterSelectDaisBuilder.cs`. Spec §14 has the current list; `/webkit-context T00007` refreshes the map.
- MT-01 and MT-02 run after TASK-17 – TASK-24, on the ported UI. MT-01 now walks every race, gender and class body on the dais (spec §12).
- Q-01 — real opcode values for character create and delete. Blocks MT-05 only; implementation proceeds on the provisional block (spec D-02).
- Q-02 — the real create-packet field order and width. Spec v1.3: the server procedure's fields are known (`Family`, `Job`, `Sex`, `Slot`, `CharName`, `Hair`, `Face`, `Size`, `Grow`). Blocks MT-05.
- ~~Q-03 — real faction, race and class ids and the matrix~~ — answered 2026-11-06 by D-17 (`dev_characters.sql`, checked against `BaseGearsDefs`).
- Q-04 — the server's own name rules. Rename (T00005) allows 1 – 30 characters and creation 3 – 16; both are presentation.
- Q-05 — character slot count, and whether the server chooses the slot. The client roster holds 10, and the list carries no slot field (A-06).
- Spec status is **Draft** until Q-01, Q-02, Q-04 and Q-05 are answered; by spec D-02 no task is blocked by them.
- ROADMAP drift (context.md R-05): `ROADMAP.md` lists T00007 as "Character Texturing & Equipment Appearance" and T00006 as "Character Creation", while the folders hold the opposite. Reconciling it is the requester's call.
- `investigation.md` in this folder documents the animation base-pose defect, fixed on 2026-11-05 in T00017's work (A-05).
---

## 5. Activity Log

- 2026-11-06 · `/webkit-specify T00007 update the specs` · **Spec v1.3, Major; plan rev 4 (24 tasks).**
  - **Owner decisions:** the empty-roster popup gets Create Character and Back to Servers (D-15); creation adds male / female (D-16); T00018 is built before this ticket.
  - **Reconciled with merged T00005 / T00017:**
    - the preview reuses the dais and its 16 `_Dais` bodies, and `CharacterPreviewStage` is retired (D-14); it could not load prefabs in a player build;
    - the options use the server's `Family` / `Job` / `Sex` ids and matrix (D-17, Q-03 answered);
    - A-07 is confirmed; A-03, A-04 and A-05 are settled.
  - **Plan:** TASK-21 – TASK-24 added; unticked TASK-15, TASK-17, TASK-19 and TASK-20 edited; ticks untouched.
  - **Status:** spec Draft (Q-01, Q-02, Q-04, Q-05), plan In Progress 15/24.

- 2026-11-05 · fixed in T00017's work (parent-ticket rule) · **Animation base pose (T00007's parked finding, fixed):** every .ANI bone carries its model-space pose at frame 0 (the 64-byte base matrix `ShaiyaAniReader` skipped); keyed bones' first keys equal it relative to their parent (checked on humf_000_normal, bones 19 and 21), and the game holds unkeyed bones in it. The importer left unkeyed bones in the mesh bind pose, so the arms stood ~10 cm off and the hands were twisted. `AniBoneTrack.BaseMatrix` is now read and `CharacterAnimationImporter.AppendBasePoseCurves` writes it as constant curves for unkeyed bones; test `AnimationBasePoseTests`.
- 2026-11-04 · `/webkit-specify` (from T00018, faction selection) · **Spec v1.2, Major.**
  - The owner moved the faction choice to the account, right after server selection (T00018 D-02). Creation drops its faction step, offers the races of `GameClient.AccountFaction`, and sends that faction (D-13).
  - Faction ids become 0 / 1. AC-03, AC-07, AC-13, AC-17 and AC-22 were rewritten; AC-27 and EC-08 were added.
  - A-08: T00018 must land first.
  - **Plan rev 3** appends TASK-20. Ticked tasks are unchanged.
  - Spec Draft; plan In Progress, 15/20.
- 2026-11-04 · `/webkit-specify` (from T00017, Character Select redesign) · **Spec v1.1, Major.**
  - The owner moved creation and deletion onto the redesigned roster's action-row Create and Delete. The empty card, "+ Create" card and long-press are retired (D-11). AC-01, AC-02 and AC-10 were rewritten.
  - T00005's refactor retired `ScreenUi`, so the UI is re-authored as prefabs (D-12, NFR-04). `DeleteCharacterPopup` and `CharacterOptionButton.prefab` are new in §8.
  - A-07: T00017 must land first.
  - **Plan rev 2** appends TASK-17 – TASK-19 and §9 step 0 (the merge). Ticked tasks are unchanged.
  - Spec Draft; plan In Progress, 15/19.
- 2026-11-02 · `/webkit-implement T00007` · Implemented TASK-01..TASK-14 and TASK-16 in worktree `shaiya-mobile-T00007` on branch `T00007` (`bundleVersion` 0.6.0 → 0.7.0, `AndroidBundleVersionCode` 6 → 7); EditMode 205/205 and PlayMode 110/110 passed with 0 new project-script warnings · 15/16 tasks (`TASK-15` awaiting MT-01/MT-02 interactive Editor walk)
- 2026-11-01 · `/webkit-specify T00007 character creation flow` · Created spec v1.0 and plan rev 1 (16 tasks, 21 files) from context.md v1; four scope decisions taken by the requester and recorded as D-01 (no gender/appearance in v1), D-02 (provisional wire values, T00005 precedent), D-03 (create + delete), D-04 (`character-options.json`) · spec Draft
- 2026-11-01 · `/webkit-context T00007 …` · Mapped the ticket: context.md v1, dependency-map.md, touched-files.md · no spec yet
