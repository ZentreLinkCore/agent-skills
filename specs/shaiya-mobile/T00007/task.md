# Task Tracker — Character Creation & Deletion

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00007 (shaiya-mobile) |
| Feature | Character Creation & Deletion |
| Branch | `T00007` |
| Spec | [spec.md](./spec.md) — version 1.2, status Draft |
| Plan | [plan.md](./plan.md) — revision 3, status In Progress |
| Last Updated | 2026-11-04 by `/webkit-specify` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-11-04 | Spec v1.2 Draft (Major: no faction step; the account's faction from T00018) · plan rev 3, 20 tasks |
| Implement | plan.md | 2026-11-02 | 15/20 tasks (revs 2–3 added TASK-17 – TASK-20; TASK-15's suites must re-run after them) |
| Verify | verify.md | — | — |
| Code review | code-review.md | — | — |
| Design review | design-review.md | — | — |
| Fix | — | — | — |

**Done:** 15/20 tasks · 0/0 required findings fixed

**Next step:** `/webkit-implement T00007` for TASK-17 – TASK-20, after plan §9 step 0 (T00005's refactor, T00017 and T00018 merged into `main`, then `main` merged into `T00007`). Then TASK-15, then `/webkit-verify T00007`.

---

## 2. Plan Tasks

### Preparation

- [x] TASK-01 — Register the four new opcodes as data
- [x] TASK-02 — Add the character options resource
- [x] TASK-03 — Load and validate the character options

### Backend (network layer)

- [x] TASK-04 — Create and delete packet structs
- [x] TASK-05 — `GameClient` create and delete methods
- [x] TASK-06 — `FakeShaiyaServer` create and delete branches
- [x] TASK-07 — `EmbeddedDemoServer` branches and the creation scene name

### Frontend Integration (screens)

- [x] TASK-08 — Character preview stage
- [x] TASK-09 — Creation screen layout and option state machine
- [x] TASK-10 — Name validation, Create submit and result mapping
- [x] TASK-11 — Creation scene and build settings
- [x] TASK-12 — Create entry points on the select screen
- [x] TASK-13 — Delete affordance and typed confirmation
- [ ] TASK-17 — Port the creation screen to authored prefabs (rev 2)
- [ ] TASK-18 — Delete confirmation as a Popup variant (rev 2)
- [ ] TASK-19 — Wire the action row's Create and Delete (rev 2) — waits on T00017 (A-07)
- [ ] TASK-20 — Creation starts at race from the account's faction (rev 3) — waits on T00018 (A-08)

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

- Plan §9 step 0 (rev 2) — T00005's editor-first refactor and T00017 merged into `main`, then `main` merged into `T00007`. Until then the branch builds its UI with `ScreenUi`, which T00005's refactor removed, so it does not compile on the new base. Blocks TASK-17 – TASK-19
- A-07 — T00017 (Character Select redesign, spec v1.0 Draft) authors the action row's Create and Delete; TASK-19 wires them
- A-08 — T00018 (faction selection, spec v1.0 Draft) provides `GameClient.AccountFaction`; TASK-20 reads it
- MT-01 and MT-02 now run after TASK-17 – TASK-19, on the ported UI. Earlier notes: — Interactive Editor Play Mode visual gate (`TASK-15` manual half): open `Login.unity` in `d:\ShaiyaServer\shaiya-mobile-T00007`, verify all four race models (`Human`, `Elf`, `Vail`, `Deatheye`) appear upright, scaled and centred on the preview stage, and create/enter/delete a character against `EmbeddedDemoServer`. Automated halves of `TASK-15` (`EditMode` 205/205, `PlayMode` 110/110) and Build Settings registration of `Assets/Scenes/CharacterCreate.unity` are complete
- Q-01 — Real opcode values for character create and delete — blocks MT-05 only; implementation proceeds on the provisional block (spec D-02)
- Q-02 — Real create-packet field order and width, and whether it carries fields beyond slot/faction/race/class/name — blocks MT-05; affects spec §8 structs
- Q-03 — Real faction, race and class ids and the valid combination matrix — blocks the final contents of `character-options.json` and AC-22 against a live server
- Q-04 — The server's own name rules and exact rejection codes — blocks the FR-06 message mapping; the client rules are a safe subset until answered
- Q-05 — Character slot count, and whether the server chooses the slot — blocks the FR-04 `Slot` field and EC-03
- Spec status is **Draft** until Q-01…Q-05 are answered; by spec D-02 no task is blocked by them
- ROADMAP drift (context.md R-05): `ROADMAP.md` lists T00007 as "Character Texturing & Equipment Appearance" and T00006 as "Character Creation", while the folders hold the opposite. Reconciling it is the requester's call
- `investigation.md` in this folder documents a parked, unrelated animation defect; set aside by the requester (spec A-05) and left untouched

---

## 5. Activity Log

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
