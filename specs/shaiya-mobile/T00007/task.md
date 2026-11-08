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
| Implement | plan.md | 2026-11-09 | 19/20 tasks. T00018 merged into `T00007`; TASK-20 built. EditMode 476/476, PlayMode 165/165 |
| Verify | verify.md | — | — |
| Code review | code-review.md | — | — |
| Design review | design-review.md | — | — |
| Fix | — | — | — |

**Done:** 19/20 tasks · 0/0 required findings fixed

**Next step:** TASK-15 — the manual Editor visual gate (MT-01, MT-02) in `d:\ShaiyaServer\shaiya-mobile-T00007`; the automated halves are green. Then `/webkit-verify T00007`. `/webkit-specify` should ratify the opcode move to 785–788 in spec §8 and D-10.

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
- [x] TASK-17 — Port the creation screen to authored prefabs (rev 2)
- [x] TASK-18 — Delete confirmation as a Popup variant (rev 2)
- [x] TASK-19 — Wire the action row's Create and Delete (rev 2)
- [x] TASK-20 — Creation starts at race from the account's faction (rev 3)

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

- Plan §9 step 0 — **complete 2026-11-09.** T00005, T00017 and T00018 are all in `main`, and `main` is merged into `T00007`. The first merge (2026-11-08, 111 conflicts) is commit `b934876`; the T00018 merge resolved 8 more. Nothing blocks TASK-17 – TASK-20 any more
- A-07 — T00017 (Character Select redesign, spec v1.0 Draft) authors the action row's Create and Delete; TASK-19 wires them
- ~~A-08 — T00018 provides `GameClient.AccountFaction`~~ — **cleared 2026-11-09**: T00018 is in `main` and merged into `T00007`; TASK-20 reads `GameClient.AccountFaction` and sends it
- MT-01 and MT-02 now run after TASK-17 – TASK-19, on the ported UI. Earlier notes: — Interactive Editor Play Mode visual gate (`TASK-15` manual half): open `Login.unity` in `d:\ShaiyaServer\shaiya-mobile-T00007`, verify all four race models (`Human`, `Elf`, `Vail`, `Deatheye`) appear upright, scaled and centred on the preview stage, and create/enter/delete a character against `EmbeddedDemoServer`. Automated halves of `TASK-15` (`EditMode` 205/205, `PlayMode` 110/110) and Build Settings registration of `Assets/Scenes/CharacterCreate.unity` are complete
- **Opcode collisions (found and FIXED, twice)** — this ticket's provisional create / delete block collided first with T00005's shipped character-edit opcodes (775–780) and then, after the T00018 merge, with T00018's faction opcodes (781–784). Neither was cosmetic: the receiver dispatches on the value, so `FakeShaiyaServer` answered a create from the wrong branch and the client timed out with "Connection lost". The block now sits at **785–788**, collision-free across all 27 opcodes, and `OpcodeTable.Parse` throws on a duplicate value. Spec D-02 allows moving provisional values without a spec version, but spec §8's table and D-10 still read 775–778 and need `/webkit-specify` to ratify **785–788**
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

- 2026-11-09 · `/webkit-implement T00007` · **T00018 merged; TASK-20 complete. 19/20.** EditMode 476/476, PlayMode 165/165.
  - **Merge (8 conflicts).** `CharacterActionsView.UnimplementedActions()` was a true two-way merge — T00007 removed Create and Delete, T00018 removed Change Faction — so only Settings is left. T00018 retired the empty-roster popup, so `emptyRosterPopup` went with it and both roster branches now wire Create / Delete and Change Faction. `main` had shipped its own 0.9.0, so the version was recomputed to **0.10.0 / bundleVersionCode 10**.
  - **TASK-20.** Faction ids are 0 (Light) / 1 (Fury); the faction step, `_selectedFaction`, `BuildFactionRow` and `SelectFaction` are gone. The screen reads `GameClient.AccountFaction` (seam `AccountFactionOverride` for tests without a live client) and sends it. AC-27 shows "Choose a faction first" with Create disabled and Back still usable. The faction row was removed from the prefab by a throwaway editor script, since Unity has to re-serialise it.
  - **Opcode collision, round two.** T00018 owns 781–784, which is exactly where this ticket's block had been moved after the T00005 collision. Creates timed out as "Connection lost" again. The block is now **785–788**. `OpcodeTable.Parse` throws when two names claim one value, so a third collision fails at load rather than as a mystery timeout (`DuplicateValue_FailsAtLoadNamingBothOpcodes`). T00018 already had `ShippedAsset_GivesEveryNameItsOwnValue`, which would have caught it — it had simply never run on this branch before their merge.
  - **`CharacterOptionsTable` rejected faction id 0**, because `id == 0` was its "field missing" sentinel and D-13 makes Light legitimately 0. Every create test failed with "Character options unavailable". Factions now validate on name plus a duplicate-id guard; races and classes keep the sentinel.
  - **Regression found and fixed (mine):** T00007's `FakeShaiyaServer` snapshots the roster per socket so create and delete can change what a connection sees. T00018's `AC08_ChangingToFury` sets `Characters` after the socket has already asked once and expects the refetch to see it, so it got the stale empty snapshot and the roster had no slots. Proven by running that fixture against clean `main` (21/21) and against this branch (20/21). `Characters` is now a property whose setter drops the snapshots.
  - **Bookkeeping fixed after the merge:** opcode names 23 → 27, registered packet types 20 → 24, and `AllReachableCombinations` — its cross-faction case asserted `IsValidCombination(1, 3, 1)` is false, which was Light+Vail before D-13 and is Fury+Vail (valid) after, so it now asserts against Light = 0.
  - A bulk find-replace of the opcode values also rewrote T00018's own assertions in `ShippedAsset_GivesEveryNameItsOwnValue`; restored to 781–784.
- 2026-11-08 · `/webkit-implement T00007` (worktree `shaiya-mobile-T00007`) · **§9 step 0 merge + TASK-17, TASK-18, TASK-19 complete.** 18/20.
  - **Merge (uncommitted).** T00005 and T00017 were already in `main`; T00018 was deliberately left out, so TASK-20 stays blocked. 111 conflicts: 100 art files took `main`'s (T00017 re-exported `UI/CharacterSelect` and `UI/Login`), `CharacterSelectScreen.cs` and `LoginFlowTests.cs` took `main`'s per §9, and the network layer (`OpcodeTable`, `PacketSerializer`, `GameClient`, `FakeShaiyaServer`, `PacketSerializerTests`) is a union of both tickets.
  - **`NetworkSessionManager` kept both sides**, not one: `main`'s richer three-character demo roster seeds the list, and T00007's mutable `_characters` snapshot is still what the list response returns, so create and delete change the roster (TASK-07).
  - **Deleted with `ScreenUi`:** `CharacterSelectChrome.cs`, `LoginChrome.cs` and `CharacterSelectChromeTests.cs` — T00007-branch-only builders of the architecture T00005 retired, referenced by nothing on the merged base (TASK-17 Done When: `grep -rn "ScreenUi" Assets/` is clean).
  - **Version recomputed from the new base** (§9 step 0): `main` had shipped 0.8.0, so `bundleVersion` is 0.9.0, `AndroidBundleVersionCode` 9, and this ticket's CHANGELOG entry moved off the now-colliding `0.7.0` heading to `0.9.0`. Phase 7 confirms rather than re-bumps.
  - **TASK-17 (code half):** `CharacterCreateScreen.cs` ported to nine `[SerializeField]` references; the only thing it instantiates is the new `CharacterOptionButton` (new file) into an authored row. The TASK-09/10 state machine, name gating, result mapping and `_busy` guard are unchanged.
  - **TASK-18 (code half):** `DeleteCharacterPopup.cs` on the `ServerConfigPopup` pattern — `Open(string)`, exact case-sensitive gating (D-09), `Confirmed`, `ShowError`, `SetBusy`.
  - **TASK-19:** `CharacterSelectScreen` gained `deletePopup`, Create always pressable (AC-01/AC-02), Delete following the selection, and the confirmed-delete round trip with spec §8's messages. `CharacterActionsView.UnimplementedActions()` no longer lists Create and Delete (plan drift: that file is not in TASK-19's list, but leaving it would re-disable both buttons).
  - **Tests:** `CharacterCreateScreenTests` and `CharacterCreateFlowTests` now mount the prefabs; the delete cases drive the action row and the authored popup instead of v1.0's card affordance. `OpcodeTableTests` expects 23 opcode names, not 17.
  - **Prefabs** (`CharacterCreateScreen`, `CharacterOptionButton`, `DeleteCharacterPopup` + the roster nesting + `CharacterCreate.unity`) were generated by a throwaway `Assets/Editor` builder run under `-executeMethod`, so Unity serialised them itself and their GUIDs and references are correct by construction; the builder was deleted afterwards, leaving only the authored assets, as T00005 D-16 intends.
  - **Bug found by the new tests and fixed:** `SelectServerAsync`'s `finally` calls `SetRowsInteractable(true)`, which blanket-enables every button in `_rows`. Delete belongs in `_rows` so it locks during a request, but that loop then undid its selection rule. `SetRowsInteractable` now re-applies Delete's rule after the loop, exactly as it already did for READY.
  - **Suites:** EditMode 423/432 (`-Fast`), PlayMode 127/129. Every remaining failure is pre-existing or environmental, none from this ticket: 8 EditMode + 1 PlayMode are `CharacterSelect.unity`'s dead dais GUID `a1c0c3c9…` (the scene is byte-identical to `main`'s and the GUID exists in no art build — `main`'s own 0.8.0 notes describe this, remedy `Shaiya > Rebuild Character Select Dais`), and 1 PlayMode is the Addressables play-mode catalog, which lives in `Library/` and is not mirrored into the shadow project.
  - **Worktree setup** (gitignored, nothing committed): `tools/asset-extractor/staging` junctioned from the main checkout and `Assets/Art/Generated` (566 MB) copied from it, because both are machine-local and a fresh worktree has neither. Without them 11 unrelated tests fail.
  - **Plan drift:** §9 step 0's opcode ranges were wrong (see §4, Opcode collision — found and fixed); `CharacterActionsView.cs` edited outside TASK-19's file list.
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
