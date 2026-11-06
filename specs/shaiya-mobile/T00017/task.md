# Task Tracker — Character Select Redesign (Figma 35:21)

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00017 (shaiya-mobile) |
| Feature | Character Select Redesign (Figma 35:21) |
| Branch | `T00017`, checked out in worktree `../shaiya-mobile-T00017` (merge of `T00005` at `9ab2cf5`) |
| Spec | [spec.md](./spec.md) — version 1.2, status **Done** |
| Plan | [plan.md](./plan.md) — revision 7, status Done |
| Last Updated | 2026-11-06 — code-review fix pass v1.1: #1 – #5 fixed; code review APPROVED; close re-checked, ticket **Done** |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-11-06 | Spec **v1.2 Approved** (Major: D-15 – D-22, FR-10, AC-24 – AC-31; Minors: D-23 crossbow left, D-22 highlight colour, D-24 Q-01 answered, D-25 AC-30 / EC-06 restated) · plan rev 7, 14 tasks (2 retired), no open question |
| Implement | plan.md | 2026-11-06 | **12/12 tasks** (TASK-06, TASK-09 retired) · final run EditMode 421/421, PlayMode 121/121 · version stays 0.7.0 (CHANGELOG lines added) · uncommitted |
| Verify | [verify.md](./verify.md) | 2026-11-06 | **v2.1** — ✅ **PASS (after fix pass v2.1)**, full run v2 against spec v1.2: 28/28 AC met · READY FOR MERGE |
| Code review | [code-review.md](./code-review.md) | 2026-11-06 | **v1.1** — APPROVED (after fix pass v1.1): #1 HIGH, #2 – #3 MEDIUM, #4 – #5 LOW all fixed · READY TO MERGE |
| Design review | design-review.md | — | — |
| Fix | code-review.md · verify.md | 2026-11-06 | `--code-review` (v1.1): #1 save prompt before the dais rebuild opens a scene, #2 validate before touching the scene, #3 `CharacterSelectDaisBuilderTests` (26), #4 / #5 doc fixes · EditMode 448/448 (`-nographics`), PlayMode 121/121. Earlier: `--verify` v2.1 (#1 popup order, #2 GPU stand-in) |

**Done:** 12/12 tasks (2 retired) · verify v1: 4/4, v2: 2/2 closed · code review v1: 5/5 closed · ticket Done

**Next step:** `/webkit-summarize T00017`

- **Before merge (user):** commit and push the worktree's changes on `T00017` (all uncommitted), then merge after PR #9 (T00005).

---

## 2. Plan Tasks

### Preparation

- [x] TASK-01 — The CharacterPreview layer and its render texture (rev 4: 1920 × 1280)

### Backend

None.

### Frontend Integration

- [x] TASK-02 — CharacterDaisPreview: bodies, weapon, pose, GPU guard (rev 4) — ticked by fix pass v1.1
- [x] TASK-03 — The dais rig: 16 slim bodies, camera, display (rev 5: + the rebuild tool)
- [x] TASK-04 — Ten slots in pages of five, and the banned-sprite check (rev 4)
- [x] TASK-05 — Side-panel values and header actions (rev 4)
- [ ] ~~TASK-06 — Stats panel~~ — retired, plan rev 3 (FR-04 retired per D-14, verify v1 Case 1)
- [x] TASK-13 — PlateButton label colours (rev 4, new; D-22)
- [x] TASK-07 — Enter Realm plate and the status line (rev 4)
- [x] TASK-08 — Roster behaviour: nothing selected on arrival, Enter Realm state, dais, popup (rev 4)
- [x] TASK-14 — Enter Realm's label in the gold's highlight colour (rev 6, new; D-22 Minor)
- [ ] ~~TASK-09 — Swap in the text-free art~~ — retired, plan rev 7 (Q-01 answered by the art in place, D-24)
- [x] TASK-11 — Owner-built side panel: labels, one-template empty slots, kill-rank badge (rev 2)
- [x] TASK-12 — Character cards on the empty slots; old roster parts out; Back top-right (rev 2)

### Validation

- [x] TASK-10 — Full suites and visual comparison with Figma

---

## 3. Findings to Fix

### From `/webkit-verify` v1 ([verify.md](./verify.md)) — 2026-11-06 — **all closed** by fix pass v1.1

- [x] **#1 REQUIRED FIX** — an empty account still gets `EmptyRosterPopup`, against FR-08, AC-18 and AC-19 (`CharacterSelectScreen.cs:268, 364-368`; `CharacterSelectionUI.prefab:489`). This needs the owner's decision first: with Back deleted (D-14), the popup's button is the only way back for an empty account. *Spec v1.2 (2026-11-06): the owner kept the popup (D-20, FR-08 amended), so the code now matches the spec; `/webkit-fix` records it in verify.md.* — already resolved 2026-11-06
- [x] **#2 REQUIRED FIX** — `ReadyButton` reads "READY", and has no `PlateButton` gold/bronze swap, against FR-06, AC-14 and AC-15 (`CharacterActions.prefab:188`) — fixed 2026-11-06. *Spec v1.2 adds:*
  - *the label turns white on gold (D-22, plan TASK-13) — still open, for `/webkit-implement`;*
  - *~~`CharacterSelectScreen.cs:320` must stop leaving Enter Realm interactable with nothing selected (plan TASK-08)~~ — wrong: `ShowCharacters` ends in `ClearSelection()` (`:350`), which disables it after `:320`. Measured in the fix pass: non-interactable on arrival. No change needed.*
- [x] **#3 REQUIRED FIX** — `CharacterDaisPreview.Show` has no `SystemInfo.graphicsDeviceType == Null` guard, against FR-05, AC-23, NFR-05 and EC-04 (`CharacterDaisPreview.cs:94`) — fixed 2026-11-06
- [x] **#4 REQUIRED FIX** — the spec is stale against six owner decisions: ten scrolling slots; no selection on arrival; per-character dais bodies, weapons and clip with a 1920×1280 texture; TP/DP `0` when unknown (against NFR-01); working header actions; touch exceptions. Closed by `/webkit-specify T00017` (Major v1.2, Case 2), not by code. *Spec v1.2 written 2026-11-06 (D-15 – D-22; the owner chose pages of five over scrolling); `/webkit-fix` records it in verify.md.* — already resolved 2026-11-06

**Optional:** Improvement #1 (the planned `CharacterSelectRedesignTests` and the AC-22 allocation test), Improvement #2 (stale comment).

### From `/webkit-verify` v2 ([verify.md](./verify.md)) — 2026-11-06

- [x] **#1 REQUIRED FIX** — `EmptyRosterPopup` precedes `CharacterSelection` among `CharacterSelectionUI.prefab`'s root children (`:453` vs `:455`), so with 0 characters the popup draws under the roster and its backdrop does not block the page bar or header actions (FR-08, AC-18). Move it after `CharacterSelection`; add a sibling-order test. — fixed 2026-11-06
- [x] **#2 REQUIRED FIX** — `DaisControllerTests.UseDaisBodies_…` (`DaisControllerTests.cs:151`) calls `Show` without the `GraphicsAvailable` stand-in, so EditMode fails under `-nographics` (spec §14 verify v1 #3; `run-tests.ps1:228`). Add the SetUp / TearDown stand-in. — fixed 2026-11-06

**Optional (v2):** Improvement #1 (literal tests for AC-13's 20 cycles, AC-15's no-enter, AC-22's 120 frames, AC-28's clicks), Improvement #2 (two "white on gold" doc comments).

**Optional, not scheduled:** None

### From `/webkit-code-review` v1 ([code-review.md](./code-review.md)) — 2026-11-06

- [x] **#1 HIGH** — `CharacterSelectDaisBuilder.ExecuteMenuRebuild` (`:100`) opens `CharacterSelect.unity` in Single mode (`:127`) without `SaveCurrentModifiedScenesIfUserWantsTo`, so unsaved scene edits are silently discarded. Add the guard `DaisBodyWiring.cs:24` uses. — fixed 2026-11-06

**Optional (code review v1):** #2 – #5 — fixed 2026-11-06 (named by the owner): validate before touching the scene; builder tests; `WeaponMount` doc; bow tooltip and unused getters.

---

## 4. Waiting On

- ~~**Code review v1 #1 (HIGH) open**~~ — fixed 2026-11-06 (fix pass v1.1); the close re-checked: verify ✅ PASS, code review APPROVED, every task done, no open question → ticket stays Done.
- ~~**Specification clarification — AC-30 / EC-06**~~ — resolved 2026-11-06 by spec D-25 (Minor): the roster lock is the entering lock; an edit in flight is guarded by its popup's full-screen backdrop and locked CANCEL.
- ~~**TASK-10**~~ — closed 2026-11-06: the final full run is green (EditMode 421/421, PlayMode 121/121); MT-01 / MT-02 were waived by the owner (the UI is accepted as built).
- ~~**Full verify against spec v1.2**~~ — done 2026-11-06 (verify v2): 27/28 AC met; 2 REQUIRED FIX open (§3).
- ~~**Ticket close**~~ — closed 2026-11-06 by fix pass v2.1: verify ✅ PASS, every task ticked or retired, Q-01 answered (no open question), spec Approved → Done.
- **MT-03** (notched phone): not run, no device; AC-17's automated check is green.
- **Not this ticket's:** PlayMode `InputAllocationTests.CodeReview06_NewControlsTappedRepeatedly_AllocateZeroBytesPerFrame` (HUD) fails intermittently: a different control and frame each run, and it passed in the previous full run. No HUD or Input file is in T00017's part (verify v2 Suggestion #2: `/webkit-investigate` as a separate ticket).
- ~~**Version**~~ — done 2026-11-06: PR #9 merged first; T00017 moved to 0.8.0 (8) and merged as PR #10 (`688b19f`).
- ~~**Branch divergence**~~ — reconciled 2026-11-06: `T00005` committed (11 commits + `.gitignore`, PR #9) and merged into `T00017` as `9ab2cf5` in worktree `../shaiya-mobile-T00017`, keeping the paged roster plus T00017's crossbow rule, dais rebuild tool and 66-bone ceiling. Not pushed.
- **Worktree setup:** `Library`, `Assets/Art/Generated` and `tools/asset-extractor/staging` are APFS clones of the main checkout's (all git-ignored). Batch runs rewrite `ProjectSettings.asset`, `.vscode/settings.json` and add a `.slnx`: restore after each run.
- **`CharacterSelectDaisBuilder` has no test** (it opens and saves the scene); exercise it manually after an art rebuild.
- ~~Owner decision on the scene-level removals~~ — resolved 2026-11-04 by D-14 (TASK-12).
- ~~Q-01 — the designer's text-free art~~ — answered 2026-11-06 by spec D-24: the label-only art in place stands; TASK-09 retired
- ~~A-01 / plan §9 step 1 — T00005's work uncommitted~~ — committed and in PR #9, 2026-11-06
- Plan §9 step 2 — T00015 edits the same prefabs and `CharacterSelectScreen.cs`. Build the two tickets one after the other, never as parallel branches
- A-02 — 10 slots per realm (D-15); T00007 Q-05 is still open on the server's real limit
- Plan §9 step 4 — close the Unity Editor before each implement, fix or verify run (batch-mode tests need the project lock)
- Plan §9 step 5 — restart the dev server before MT-01 / MT-02 so it serves T00005's fixes
- ~~Spec Status Draft~~ — Approved 2026-11-06 (owner), with Q-01 answered
- Related: T00018 (faction selection) lands after this ticket and wires Change Faction
- Related: T00007's creation and deletion now start from this ticket's Create and Delete buttons (T00007 spec v1.1, D-02). Until T00007 lands, both buttons stay disabled (FR-06)

---

## 5. Activity Log

- 2026-11-06 · merge (owner: "go ahead") · **PR #9 then PR #10 merged into `main` (`5cc3cba`, `688b19f`); T00017 ships as 0.8.0 (8).** `main` merged into `T00017` (`e5765ee`); T00017's CHANGELOG lines moved from [0.7.0] to [0.8.0], version 0.7.0 (7) → 0.8.0 (8) (`05c5b22`). summary.md §6's merge-order and version items are now done.

- 2026-11-06 · `/webkit-summarize T00017` · summary.md v1 (44 files in T00017's part + 6 via T00005, 12 decisions, 3 open items) · spec Done; branch pushed at `3450a06`, PR #10 open (after #9)

- 2026-11-06 · `/webkit-fix T00017 --code-review` (#1 required; #2 – #5 named by the owner) · **Findings #1 – #5 fixed · code-review.md → APPROVED (after fix pass v1.1) · ticket stays Done.**
  - **#1:** `ExecuteMenuRebuild` asks to save the open scenes first (`MayCloseOpenScenes` seam). **#2:** `Rebuild` validates every prefab, body code, `_Dais` prefab and the weapon table before destroying or saving anything. **#3:** new `CharacterSelectDaisBuilderTests` (26: the two scenarios, 16 codes, 6 rejects, every playable body); new `Assets/Editor/AssetPipeline/AssemblyInfo.cs`. **#4 / #5:** `WeaponMount` doc and tooltip; bow tooltip; unused getters removed.
  - #1 and #2's tests failed before (red run: 24/26), pass now. **Suites:** EditMode 448/448 (`-nographics`), PlayMode 121/121. Version stays 0.7.0; no CHANGELOG line. Spec §14 / §16 recorded.

- 2026-11-06 · `/webkit-code-review T00017` (T00017's part: 40 files over `origin/T00005`, merged + uncommitted) · **CHANGES REQUIRED: 1 HIGH, 2 MEDIUM, 2 LOW.**
  - **#1 HIGH:** the new **Shaiya > Rebuild Character Select Dais** menu drops unsaved scene edits (no save prompt before `OpenScene` Single).
  - **Runtime code:** no finding. The hand rule, `PlateButton` colours, empty roster, GPU seam and popup order are sound and tested.

- 2026-11-06 · `/webkit-fix T00017 --verify` (fix pass v2.1, worktree `../shaiya-mobile-T00017`) · **Findings #1 – #2 fixed · verify.md → ✅ PASS (after fix pass v2.1) · ticket Done.**
  - **#1:** `EmptyRosterPopup` moved after `CharacterSelection` in `CharacterSelectionUI.prefab` (one `m_Children` line). Test `ScreenPrefabTests.EveryCharacterSelectPopup_DrawsOverTheRoster`: failed before (index 1 vs 3), passes now.
  - **#2:** `DaisControllerTests` SetUp / TearDown stand in for a graphics device. `UseDaisBodies_…` passes under `-nographics`.
  - **Suites:** EditMode 422/422 (`-nographics`), PlayMode 121/121 (the intermittent HUD test passed this run). Version stays 0.7.0 (neither defect shipped); no CHANGELOG line. Spec §14 / §16 recorded; spec and plan Done.

- 2026-11-06 · `/webkit-verify T00017` (full, spec v1.2 Approved; worktree `../shaiya-mobile-T00017`) · **⚠ PASS WITH FIXES: 27/28 AC met, 2 REQUIRED FIX, 2 IMPROVEMENT.**
  - **#1:** the empty-roster popup draws under the roster (sibling order). **#2:** `DaisControllerTests` fails under `-nographics` (no GPU stand-in after v1 #3's guard).
  - **Suites:** EditMode 420/421 (`-nographics`), PlayMode 120/121 (`InputAllocationTests.CodeReview06…`, HUD; see §4).
  - **Case 1 applied:** §8 `activeLabelColor` (1, 1, 1) → `LoginAccentBright`; the label quoted as "ENTER REALM" (the owner's text) in FR-06, §8, AC-14, D-22; §8 "rank stars" → kill-rank badge. Plan unaffected; Plan Status Done (every task ticked or retired).

- 2026-11-06 · `/webkit-specify T00017` (Minor; owner: "close Q1, record it, then verify") · **Spec v1.2 Approved, plan rev 7, 12/12 tasks (2 retired).**
  - **Q-01 answered (D-24):** every sprite in use paints field names or static text only (`TA_2D_Roster_TopPills`, `TA_2D_Header_Panel`, six class cards, `TA_2D_Roster_Card_Empty`, `TA_2D_CharacterSlot_Card_Empty`). FR-09's art list, SC-02, AC-21, A-04, NFR-04 and §8 follow; TASK-09 retired.
  - **AC-30 / EC-06 restated (D-25):** the `_busy` lock covers entering; an FR-11 edit is guarded by its popup (`Popup.prefab` root: full-screen backdrop, raycast target on; CANCEL locked in flight).
  - No application file touched.

- 2026-11-06 · owner request: Enter Realm's text colour on gold should be a highlight that suits the gold, like white · **Spec Minor D-22, plan rev 6, TASK-14 done.**
  - **Colour:** the label on gold takes `CardPalette.LoginAccentBright`, RGB (1, 0.90, 0.60), the palette's highlight for the gold family. It measures 5.16:1 on the plate's average and 3.03:1 on its brightest 5 %. White measures 6.37 / 3.74, and `LoginGold` 4.50 / 2.64 (too weak in the bright streaks).
  - **Change:** one prefab value (`CharacterActions.prefab` `activeLabelColor`); the tests now assert the palette tokens. Targeted runs: EditMode 61/61, PlayMode 17/17.
  - **Waiver:** the owner accepted the UI as built, so MT-01 / MT-02 (the Figma comparison) are waived.

- 2026-11-06 · `/webkit-implement T00017` (worktree `../shaiya-mobile-T00017`; owner approved the Draft v1.2 spec for every task but TASK-09) · **10/12 tasks; EditMode 421/421, PlayMode 121/121; uncommitted.**
  - **TASK-13:** `PlateButton` takes an optional label and two colours; `PlateButtonTests` is new.
  - **TASK-07:** the Enter Realm plate is wired to its label, dark brown (0.22, 0.13, 0.02) idle and white active.
  - **TASK-08:**
    - the empty account now sees the roster under the popup (plan drift: the plan said this existed);
    - the label colours are asserted on arrival, after a tap, across page turns and through the entering lock;
    - `TheEmptyRoster_OpensThePopup_WhoseButtonReturnsToTheServers` is new;
    - AC-31's empty page 2 is covered.
  - **TASK-01 / 04:** the render-texture size; `NoBannedSpriteIsReferenced`, which checks GUIDs and by-name references.
  - **AC-22:** `TheDaisScripts_RunNothingPerFrame`.
  - **TASK-03 / 05:** confirmed.
  - **Plan drift:**
    - `:320` needed no change;
    - the empty roster was not built before this run;
    - the AC-22 test differs from the plan's;
    - the fix pass's test name was kept;
    - `EveryInspectorReference_IsWired` treats `PlateButton.label` as optional.
  - **Spec clarification:** AC-30 / EC-06 (§4).
  - **Version:** stays 0.7.0, with three CHANGELOG lines.

- 2026-11-06 · `/webkit-fix T00017 --verify` (worktree `../shaiya-mobile-T00017`, branch `T00017`) · **#2 and #3 fixed; #1 and #4 already resolved · verify.md → ✅ PASS (2 AC pending manual check) (after fix pass v1.1).**
  - **#2:** a `PlateButton` on `ReadyButton` (bronze idle, gold active), with `Sync` after each `ready.interactable` write. The owner's "ENTER REALM" label override is kept.
  - **#3:** the `GraphicsAvailable` guard. The EditMode dais tests stand in for a device, so `-nographics` runs still cover them.
  - **Tests:** four regression tests failed before and pass now. EditMode 413/413, PlayMode 120/120, dais subset under `-nographics` 23/23.
  - **Plan:** TASK-02 ticked. No version change (unreleased branch work). Uncommitted.
- 2026-11-06 · branch reconcile and spec Minor (owner request: worktree for T00017's fixes) · **T00005 committed and pushed (PR #9), merged into T00017 as `9ab2cf5`; spec Minor D-23; plan rev 5.**
  - **Crossbow:** the two branches disagreed. At the owner's request it was checked against the game's ranger clips: left hand, like the bow (D-23).
  - **Kept from `origin/T00017`:** the weapon-hand code, `CharacterSelectDaisBuilder` (ported to `_Dais` prefabs), the 66-bone ceiling, the eager art build, and the dev SQL notes.
  - **Merge checks:** EditMode 410/411 (an art-build timeout, then fixed), Art 58/58, PlayMode 119/119.
- 2026-11-06 · `/webkit-specify T00017` (verify v1 Finding #4, Case 2) · **Spec v1.2 (Major), plan rev 4.**
  - **Owner's answers this run:** pages of five (D-15, over `origin/T00017`'s scroll); keep the empty-roster popup as the way back (D-20); "Enter Realm" gold / bronze; unknown TP / DP show 0 (D-21).
  - **Added during the run:** gold only once a character is selected, then a white label (D-22).
  - **Recorded from 2026-11-05:** no selection on arrival (D-16); each character's own body, weapon and select clip (D-17, A-03 retired); header actions act (D-18); design-size touch exceptions (D-19).
  - **Spec:** FR-01 / 02 / 03 / 05 / 06 / 07 / 08 rewritten; FR-10 new; AC-24 – AC-31, EC-07 new.
  - **Plan:** TASK-01 – 05, 07 – 10 rewritten against the working tree's code (mostly confirm-and-tick); TASK-13 new (`PlateButton` label colours); TASK-11 / 12 untouched; §9 gains the branch reconcile.
  - **Found while specifying:** `CharacterSelectScreen.cs:320` turns Enter Realm interactable on arrival with nothing selected; filed under Finding #2 (plan TASK-08).
  - **Status:** spec Draft (Q-01 open), plan Draft.
- 2026-11-06 · `/webkit-verify T00017` (full, initial, against `origin/T00017` `b00c83f`, read without checkout) · **v1 — ⚠ PASS WITH FIXES, FIX REQUIRED BEFORE MERGE.**
  - **ACs:** 5/23 met, 3 partial, 10 not met, 2 unverified, 3 superseded by D-14.
  - **Findings:** #1 popup still used (FR-08), which needs the owner's way-back decision; #2 READY label and no plate swap (FR-06); #3 no GPU guard (FR-05 / AC-23); #4 spec stale against six owner decisions (Case 2, `/webkit-specify`).
  - **Case 1 corrections applied** (the spec contradicted its own D-11 – D-14): FR-01 placeholders, FR-03 name / title / badge, FR-04 + AC-08 / AC-09 retired, FR-07 Back + AC-16 retired, FR-09 / AC-20 ban list. That last one allows the label-only redraws, all seven inspected.
  - **Plan rev 3:** TASK-06 retired, TASK-07 drops Back. No task ticked.
  - **Tests not run:** the Editor (PID 46891) held the project. Also found: `origin/T00017` and the T00005 working tree have diverged.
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
- 2026-11-05 · implementation (owner request, branch T00005, uncommitted) · Dais live: `CharacterDaisPreview` (rig in `CharacterSelect.unity`, layer 8, preview camera → `CharacterPreview.renderTexture` 640×1024 → `CharacterDais` RawImage 400×640) shows the clicked roster character's race (FR-05, D-04, D-10). Each race plays its `_019_select` clip once and settles into its `_000_` idle; models are textured through the T00004 D-15 atlas (logged in T00004). Races are sized from their settled pose to the Human's height, narrowed only to fit the frame. Local `tools/DevServer/dev_server.py` serves the DB's characters (read-only) so admin1's Sync shows on the roster and the dais; live probe passed. Known: the Human's select clip is a jump whose head leaves the top of the frame for ~0.5 s · EditMode 352/352, PlayMode 111/111
- 2026-11-05 · fixes from the owner's play test (branch T00005, uncommitted) · **Roster card invisible ("Empty Slot" on Sync's slot):** the CharacterSidePanel instance sits at z +32118 (override in `CharacterSelectionUI.prefab`) and TopPills / TopHeader / EmptySlot carry z −32118 to cancel it; `Slots/CharacterSlots` did not, so every card spawned ~32,000 units deep and was clipped. `CharacterSlots` now carries the EmptySlot's −32118.152; the owner's own values are untouched. `RosterCards_SitExactlyOnTheEmptySlots` now compares corners in 3D (it compared 2D and missed it). **Values missing beside Level / Class / Online time / Location:** the four TMP boxes were 11–12 units tall for a 12.6 font (line ≈14.1), and Ellipsis overflow drops a line that does not fit; boxes are now 0.165 of the card (17.3 units) on the same row centres (`CharacterSlot.prefab`), test `RosterCard_ValuesFitTheirBoxes_AndDraw` (fails on the old prefab). **Occupied slot art:** a slot with a known class now shows that class card (owner's list, Figma 35-21; Fighter/Warrior, Archer/Hunter, Defender/Guardian, Mage/Pagan, Priest/Oracle, plus Ranger/Assassin); an unknown class keeps the authored art (`ScreenPrefabRuntimeTests`). **Second jump after the select tumble:** the select clip looped and wrapped into its opening during the blend to idle; it now plays once. **Online time:** the dev server sends the current or last session from `Chars.JoinDate` / `LeaveDate` / `LoginStatus` (the DB keeps no running total); never entered = 0m · EditMode 365 + layout class 30/30, PlayMode 111/111; live probe shows Level 1 · Fighter · 0m · Erina
- 2026-11-05 · owner review of the roster card (branch T00005, uncommitted) · **Doubled class icon:** every class card paints its icon, so `CharacterSlotView` hides the Portrait image for a known class; it fills only the default card's empty ring. **Values match the painted labels (Figma 35-21):** measured in TA_2D_Roster_Card_*.png (colons end at x 254/255/322/288 px, glyphs stand on rows 57/88/119/150 of 187); each value box now starts 7 px after its colon, sits on its label's baseline (TMP Baseline alignment), size 13.2 (the painted 17-px glyphs), colour (176,181,185) like the labels (`CharacterSlot.prefab`). **Kill rank:** the provisional CharacterListEntry gains `Kills` (u32, `Chars.K1`, `UnknownKills` = not sent) after OnlineSeconds; `RosterFields.Fill` sets `PvpKills`, so the side panel badge shows the rank table's insignia; dev server sends K1. **DB (owner request):** Sync (CharID 1) set to Level 70 and K1 12288 — rank 30, `KillRank_30`, the yellow three-star. Tests added: PacketSerializer kills round-trip, `Fill_CarriesTheKillsTheRankBadgeReads`, rank badge on screen, portrait hidden/shown, `RosterCard_ValuesSitOnTheirPaintedLabels`. Not yet run in Unity (Editor open; owner runs the Test Runner); the Editor compiled the changes cleanly; serializer round-trip checked outside Unity
- 2026-11-05 · owner direction (branch T00005, uncommitted) · **No selection on arrival:** `ShowCharacters` no longer selects the first character; the dais stays empty, no card is SELECTED, the side column is blank and READY (Enter Realm) is disabled until a card is clicked (`ClearSelection`). **Dais animation:** the owner found the select flourish (the Human's flip) wrong for the screen; the dais now loops each race's standard stance `_000_normal` (`vimm_000_nomal` for the Vail; scene `poseStates`), chosen from rendered contact sheets of every standing clip: `_000_normal` faces front and stays calm for all four races, `_016_idle1` turns the body away (the Human shows its back), `_017_idle2` fidgets. An earlier note that `_000_normal` sinks the Vail and Deatheye was wrong: their root keys read 0 but the rendered frames stand at normal height. **Side column defaults:** TP / DP read 0 when unknown, Name and Title are empty instead of "—" (`CharacterSidePanelView.Bind`). **READY re-enabled by the load:** `SelectServerAsync`'s `finally` re-enabled every roster row, READY included, after `ShowCharacters` disabled it; `SetRowsInteractable` now enables READY only with a chosen character (regression `LoginFlowTests.Roster_EnterRealmWaitsForAClickedCharacter`, red before the fix). Tests updated: arrival / click flow (EditMode layout tests, PlayMode `ScreenPrefabRuntimeTests`), dais stance in `TheCharacterSelectScene_AuthorsTheDais`, side panel defaults · EditMode 369/369, PlayMode 112/112; live probe: arrival empty with Enter Realm disabled, click shows Sync in `humf_000_normal` with the yellow three-star. **Spec note:** T00017 still describes the first character as selected on arrival and the select pose on the dais; a `/webkit-specify` pass should record these owner decisions
- 2026-11-05 · owner decision: **flip once on click, then stand** · the dais `poseStates` are back to each race's `_019_select`; the clip plays once (non-looping) and its exit transition settles into the race's `_000_` stance, which loops. `TheCharacterSelectScene_AuthorsTheDais` now checks select → one-shot → `_000_` stance that loops. Not yet run (Editor open)
- 2026-11-05 · owner question "is this really the behaviour, and the outfit?" checked against the client data · **Select behaviour confirmed:** the body type's action table (`Character/Human/humf_action.alt`, AL3) gives each action a play mode — 01 loop (normal, walk, run, sit…), 02 play once then return (select, jump, attacks, emotes, idle1/idle2), 00 play once and hold (die) — so the select flourish returns to the `_000_normal` stance, as built. Whether the select screen also plays the idle fidgets is not in the data. **Outfit corrected:** the race models wore `co_…003` parts, a costume (entry 21 of 24 in `humf_upper.MLT`, after the duel and event sets); Sync has no items. The models now use entry 0 of each part list (`<body>_torso001`, `_lower001`, `_hand001`, `_boots001`), the probable no-equipment look; not provable from data because `Item.SData` (item → model index) is encrypted. Rebuilt the prefabs and re-ran the dais setup; test `NoEquipmentLookTests`. Open: each race has one body type (`humf`, `elmm`, `vimm`, `demf`); female and other class builds (`huwf`, `humm`…) belong with T00007 creation
- 2026-11-05 · owner request: Sync equips a weapon, drawn with the item's exact look · **DB:** Atrum Shaton (item 2138, two-handed sword, level 70) equipped on Sync through `usp_Save_Char_Item_Add_E` (Bag 0, Slot 5, Quality 1200, ItemUID 900000000000001). **Item → look:** `Item/Item.SData` is SEED-encrypted; `ShaiyaSeed` ports Parsec's decryption (MIT, github.com/matigramirez/Parsec; tables copied with the licence, decrypt only; byte-identical to Parsec's output). `ShaiyaItemTableReader` reads the episode-6 records (131 bytes after Model in this client — measured, the table ends exactly). Atrum Shaton = Model 71 → `02.ITM` look 71 → `02151.3DO` / `02151.dds` (`ShaiyaItmReader`, `Shaiya3doReader`). **Art:** `WeaponArtBuilder` (Shaiya > Build Weapon Art) builds 3,825 weapon items (types 1–15) into 366 meshes, 381 materials and `WeaponModelTable` under `Assets/Art/Generated/Weapons`. **Grip:** the client's ITM files (unlike later IT2) hold no per-body bone transforms, so the mount is derived and chosen from rendered poses: `CharacterPrefabBuilder.AddWeaponMount` puts a `WeaponMount` under the right hand (the hand bone with two finger chains on −X; Human/Deatheye Bone_21, Elf Bone_22, Vail Bone_19) with the hilt across the fist and the blade out of the little-finger side — the owner was not sure whether Shaiya Core shows the sword in hand or on the back on this screen; to be checked against the game. **Protocol:** CharacterListEntry gains WeaponType / WeaponTypeId (u8, u8; 0 = none) after Kills; the dev server reads CharItems Bag 0 Slot 5; the dais shows the look from the table. Tests: `WeaponArtTests`, dais weapon test, serializer round-trip, scene wiring · EditMode 378/378, PlayMode 112/112; live probe: dais shows `02151` in Sync's hand
- 2026-11-05 · owner corrections · after the flip the character loops its `_016_idle1` (controller transition select → idle1, `CharacterPrefabBuilder.AfterSelectStateMarker`; `_000_` stays the fallback); the weapon is held blade up, in front (the blade now leaves the fist on the thumb side). Code and tests updated; prefab rebuild and dais re-setup pending (Editor open)
- 2026-11-05 · owner screenshot of the official Shaiya character-creation video (Human fighter, beginner outfit, sword) supersedes the previous entry · **after the flip** the character stands still in its `_000_` clip (the idle1 loop is reverted); **the weapon** hangs from the right hand pointing out, down and forward, ~37° below horizontal: `CharacterPrefabBuilder.RestingBladeDirection` (−0.65, −0.5, −0.57), applied by `AimWeaponMount` in the standing pose (skeleton restored to rest before saving). The screenshot also confirms the no-equipment outfit. Tests: scene (select → `_000_` stance) and `WeaponArtTests` (blade along the resting direction when standing)
- 2026-11-05 · owner: "match Shaiya Core exactly" · **weapon handling from the game's data, not estimates:** rendering the client's weapon models on the right-hand bone with no offset reproduces the official video (Long Sword 01001 hanging down and out from the fist in the standing pose); the episode-6 .ITM files carry no grip transforms because the meshes are authored in the hand bone's space. `AddWeaponMount` now places the mount on the right-hand bone with identity; the derived fist grip and the screenshot-estimated `RestingBladeDirection` / `AimWeaponMount` are removed. **Behaviour:** flip once, then the `_000_` stance, per the action table (select = play once and return) and the owner's screenshot; idle1 is not used. Test `WeaponArtTests`: mount at identity on Bone_21; standing, the blade hangs down and out to the right
- 2026-11-05 · owner: "match Shaiya Core exactly" (follow-up) · **Animation base pose (T00007's parked finding, fixed):** every .ANI bone carries its model-space pose at frame 0 (the 64-byte base matrix `ShaiyaAniReader` skipped); keyed bones' first keys equal it relative to their parent (checked on humf_000_normal, bones 19 and 21), and the game holds unkeyed bones in it. The importer left unkeyed bones in the mesh bind pose, so the arms stood ~10 cm off and the hands were twisted. `AniBoneTrack.BaseMatrix` is now read and `CharacterAnimationImporter.AppendBasePoseCurves` writes it as constant curves for unkeyed bones; test `AnimationBasePoseTests`. With the game's pose, the no-offset weapon in the right hand points out to the right and forward, slightly down — as the official video shows from its raised camera; the two-handed ready stance now holds the sword in a proper guard
- 2026-11-05 · owner: the weapon looked cut off on the device simulator · the 400×640 (5:8) dais frame was sized for a standing body; a two-handed blade held out to the side ran past its edge. The `CharacterDais` RawImage is now 960×640 with `CharacterPreview.renderTexture` 1536×1024 (same height, so the character's size is unchanged; transparent around the character, overlapping nothing). Scene test: the frame keeps the render's aspect and is at least 1.4 wide. Live probe: Atrum Shaton shows whole
- 2026-11-05 · owner: "not really holding the weapon; should stand in the centre of the circle" · **Grip:** with no offset the guard sat on the wrist bone and the handle ran up the forearm. `AddWeaponMount` now puts the mount in the palm (mean of the wrist and both finger chains' joints) and `AimWeaponMount` points the blade, standing, along `RestingBladeDirection` (−0.75, −0.56, −0.35): out and down ~37° below horizontal as the dais camera sees it, fitted to the official screenshot (the game's grip numbers are not in this client's .ITM data); the guard sits `GuardPastPalm` 0.05 past the palm. **On the circle:** the backdrop's rune circle is centred at (0.499, 0.178) of the screen (measured on the empty dais); the `CharacterDais` frame is anchored there with its pivot at the feet's place in the render (0.50, 0.05), so the feet land in the circle on any screen size. Tests: `WeaponArtTests` (palm, resting direction), scene test (pinned to the circle, pivot at the feet). Live probe: Sync stands in the circle holding Atrum Shaton
- 2026-11-05 · owner: "not held properly and cut off; check how Shaiya Core holds each weapon" · **Grip, from the game's data:** the skeletons have no weapon bone (the extra arm bones sit at the shoulders), and every weapon .3DO of all 15 types is authored grip-at-origin, blade +Y, with the handle axis at x 0.017, z 0.018 for every type — the space of the right hand's **fingers' root bone** (Human/Deatheye Bone_24), which in every race's skeleton (humf, huwf, elmm, vimm, demf) curls into the palm with +Y on the hand's thumb axis. `AddWeaponMount` now puts the mount on that bone with identity; `AimWeaponMount`, `RestingBladeDirection` and `GuardPastPalm` are removed. Rendered in batchmode (Human, Atrum Shaton, `_000_normal`): on the hand bone (entry 111) the handle ran through the glove's cuff; the palm mount with the fitted direction (entry 114) held the sword by its end; on the fingers' root the handle runs diagonally through the fist and the blade hangs out, forward and ~29° down. Stance per weapon class is in the clips (`th` / `on` / `du` / `sp` / `sf` / `bow` / `crbo` / `kn` / `rs`); types 9 and 10 share meshes, so the reverse grip comes from `rsready`. **Cut off:** the blade tip left the 960×640 frame at viewport (−0.036, −0.041). Measured over all 366 weapon meshes standing: reach p50 0.71, p90 1.17, p99 1.58, max 1.85 (spear 06341) of the old frame. The `CharacterDais` frame is now 1425×950 (×1.484, the largest that stays inside the canvas) with `CharacterPreview.renderTexture` 1920×1280 and the preview camera's FOV 25° → 36.43°, pivot 0.199, so the character keeps its exact size and place. Tests: `WeaponArtTests` (mount on Bone_24 at identity; standing, the handle lies in the fist and the blade points down and out), new `TheDais_ShowsAHeldTwoHandedSwordWhole` (every weapon vertex projects inside the frame; red before the frame change), dais pivot range updated · EditMode 380/380, PlayMode 112/112 (batchmode). Open: the left hand (dual, bow, off-hand) is not mounted; its bones are not mirrored, so it needs its own check. The select flourish still leaves the frame (body reach 2.28) as before. `CharacterPreview.renderTexture` (+ .meta) is untracked and must be added with the scene
- 2026-11-05 · owner request: characters holding a dual weapon and a spear · **DB (local, admin1):** two Human Fighters made with the game's `usp_Create_Char_R` like Sync (Family 0, Job 0, Grow 3, male), raised to Level 70; the base gear's starter spear (item 61, Bag 0 Slot 5) deleted and the chosen weapon equipped through `usp_Save_Char_Item_Add_E`: **Dual** (CharID 2, Slot 1) — Night Slayer 5178 (type 5/178, look `01151`), ItemUID 900000000000002; **Spear** (CharID 3, Slot 2) — Hell's Ruin 6178 (type 6/178, look `06341`), ItemUID 900000000000003. Sync unchanged. **Dais (batchmode render, `_000_normal`):** Dual shows one sword in the right hand and an empty left hand — a dual look is one mesh (05.ITM records hold a single mesh; their 16-byte extra is a colour and the blade's trail range along Y), so the game draws it in both hands and the dais has no left-hand mount yet. Spear is held at its grip, but `06341` is the longest weapon in the data (reach 1.85 of the old frame): its head passes the screen's bottom-left at this camera framing, beyond what any frame inside the canvas can show
- 2026-11-05 · owner: "not dual, like two swords" · **Off-hand mount:** `AddWeaponMount` now also puts `WeaponMount_L` (new `WeaponMount.IsOffHand`, serialized) on the left hand's fingers' root (Human Bone_14 under Bone_11) with identity; `CharacterDaisPreview.Arm` fills it only for dual weapons (type 5, `ShownOffHandWeapon`) and picks mounts by hand (the left arm comes first in the hierarchy). **Why identity, not mirrored:** in `_041_duready` the identity left blade points out-left, down and forward in 9/9 frames — the mirror of the right one — and forward in 7/11 and 6/11 frames of `duattack01/03` (mirrored: back in every ready frame). Standing (`_000_normal`, the dais) the off-hand blade rides up behind the left forearm. **Scene:** one m_Layer 8 override per race for the new left mounts (right mounts kept their fileIDs through the rebuild). Tests: `TheHumanPrefab_HoldsAnOffHandMountInItsLeftHand_ForDualWeapons` (Bone_14, identity, handles in both fists, blades mirrored in the dual stance), `Show_ADualWeapon_FillsBothHands_AndAnyOtherOnlyTheRight`; existing lookups pick the right-hand mount · EditMode 382/382, PlayMode 112/112; render: Dual holds Night Slayer (`01151`) in both hands. Not covered: bows (left hand), knuckles and other two-handed holds are unverified and still use the right mount only. Batchmode strips `SENTIS_ANALYTICS_ENABLED` from ProjectSettings scripting defines on each run (left as is this time)
- 2026-11-05 · owner: "one weapon looks broken; it should not be behind" · **Off-hand mirrored:** `WeaponMount_L` now carries scale (1, −1, 1), mirroring the copy along its blade: the handle keeps its place in the left fist and the blade leaves it on the thumb side, so standing (`_000_normal`, the dais) it points down and forward (−0.25, −0.49, −0.84) beside the right (−0.57, −0.48, −0.67) instead of up behind the forearm. Trade-off recorded in `AddWeaponMount`: the game's dual stance clips point the unmirrored copy forward (`_041_duready`), so combat stances may need it unmirrored. Test `TheHumanPrefab_HoldsAnOffHandMountInItsLeftHand_ForDualWeapons` now checks the mirror and that neither blade points behind the body when standing (red on the previous prefab). **Not run here:** the Editor was open (batchmode refused), so the prefab rebuild (Shaiya > Build Character Prefabs), the Test Runner and the visual check are the owner's; `WeaponMount_L` keeps its name and path, so its scene layer override stays valid
- 2026-11-05 · owner: queries to create characters (e.g. an archer), change weapon, change gender · **`tools/DevServer/dev_characters.sql`:** six run-one-at-a-time sections over the local DB using the game's own procedures — list an account's characters, find weapons a class can equip (Items class flags, Country 2 Light / 5 Fury / 6 either), create (`usp_Create_Char_R`, then the level), change weapon (Bag 0 Slot 5 via `usp_Save_Char_Item_Add_E`, `dbo.ItemUID()`), change gender / level / class, delete (`usp_Delete_Char_E`); reference table of race → class pairs (from `BaseGearsDefs`: Human 0/1/5, Elf 2/3/4, Vail 2/4/5, Deatheye 0/1/3) and class → weapon types. Guards: race/class pair, faction, taken slot, refused name, unknown character; a weapon the class cannot use is equipped with a warning. Verified against the live DB inside a rolled-back transaction (female Elf Archer created, Mirinae equipped, gender changed, deleted; every guard fired); no data kept (CharID 4 consumed by the test). **Not shown yet by the client:** gender (the roster packet has no Sex; one male model per race) and the bow's left hand
- 2026-11-05 · owner: "need to create female gender" · **Female bodies:** `PlayableRaces` / `StagingCharacterParts` gain HumanFemale (huwf), ElfFemale (elwm), VailFemale (viwm), DeatheyeFemale (dewf) — the same body type as each race's male, their six no-equipment parts (`FemaleLayout`); 8 prefabs, atlases, controllers and Addressables entries; weapon mounts land on each female skeleton's fingers' roots (right 24/23/25/25, left 14/15/17/15, matching the game data). **Protocol:** CharacterListEntry gains `Sex` (u8, 0 male / 1 female) after the weapon; `dev_server.py` sends `Chars.Sex` (restart it after updating). **Dais:** `femaleModels` / `femalePoseStates` beside `raceModels` / `poseStates`; `Show(family, weaponType, weaponTypeId, sex)` shows the race's female body for Sex 1 (falls back to the male body when none is authored), `ShownModel`; the screen passes `entry.Sex`. **Scene:** four female instances under the dais rig, each with its race's rotation and scale (so she keeps her natural height beside the male) and moved so her feet, measured standing in `_000_`, land where the male's do (shifts ≤ 9 cm); all on layer 8, hidden; select poses huwf/elwm/viwm/dewf `_019_select`. Tests: serializer Sex round-trip, `Show_AFemaleCharacter_ShowsHerRacesFemaleBody_AndOnlyIt`, scene test covers both arrays (8 distinct hidden bodies, select → `_000_`, layer 8), prefab and Addressables counts 4 → 8 · EditMode 383/383, PlayMode 112/112; renders: each female textured on the circle holding Atrum Shaton; with Night Slayer the Human female's mirrored off-hand blade crosses in front of her body in her standing pose. **DB:** Aria (CharID 5, Slot 3), female Human Fighter, Level 70, Atrum Shaton, made with `dev_characters.sql` sections 3–4
- 2026-11-05 · owner: "create a fighter, archer, ranger, mage and priest with their weapons; remove the existing characters" · **DB (admin1):** Sync, Dual, Spear and Aria (CharIDs 1, 2, 3, 5) removed with the game's `usp_Delete_Char_E` (Del = 1, restorable); five Level-70 Light characters made in one transaction with `usp_Create_Char_R` + `usp_Save_Char_Item_Add_E` (starter weapon replaced): Fighter (6, Human male, Atrum Shaton 2138), Archer (7, Elf female, Mirinae 13178), Ranger (8, Elf male, Blade of Hypocrisy 10179), Mage (9, Elf female, Draconic Staff II 12230), Priest (10, Human female, Guidance of Goddess 12179); every weapon checked to have a built look in `WeaponModelTable`. Not rendered (Editor open). Known on the dais: the bow and every other weapon sit in the right hand; the Elf Archer and Ranger wear the Elf mage body (one body per race and gender)
