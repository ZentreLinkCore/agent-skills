# Webkit Verification Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00017 (shaiya-mobile) |
| Branch | `T00017` in worktree `../shaiya-mobile-T00017`, at `9ab2cf5` (the `T00005` merge) plus 12 uncommitted files and 1 untracked (`PlateButtonTests.cs`) from the fix pass and the implement runs (base `origin/main`, 35 commits, 625 files changed; T00017's own part over `origin/T00005`: 28 files committed + 13 uncommitted) |
| Specification File | [spec.md](./spec.md) — version 1.2, status **Approved** |
| Verification Date | 2026-11-06 |
| Verification Run | v2.1 — fix pass 2026-11-06 by /webkit-fix: Findings #1–#2 fixed; not re-reviewed |

**Implementation Scope**

- **Frontend:**
  - Scripts: `CharacterSelectScreen` (empty account on the roster; `PlateButton.Sync` after every `ready.interactable` write), `PlateButton` (optional label colours), `CharacterDaisPreview` (the `GraphicsAvailable` guard), and, from the merge, `CharacterSelectionView`, `CharacterSidePanelView`, `CharacterSlotView`, `RosterFields`, `WeaponMount`.
  - Prefabs: `CharacterActions.prefab` (`ReadyButton` gains a `PlateButton`; base label `ENTER REALM`), and from the merge `CharacterSelectionUI`, `CharacterSidePanel`, `CharacterSlot`.
  - `CharacterSelect.unity` (the dais rig), `CharacterPreview.renderTexture`, layer 8 in `TagManager.asset`.
- **Backend:** None. Nothing under `Assets/Scripts/Network/**` changed in T00017's part (spec §14 Do not change).
- **Database:** None.
- **Other:**
  - Tests: new `PlateButtonTests`; changed `CharacterDaisPreviewTests`, `CharacterSelectionLayoutTests`, `ScreenPrefabTests`, `CharacterEditTests`, `ScreenPrefabRuntimeTests`.
  - `AssemblyInfo.cs` (`InternalsVisibleTo("Tests.EditMode")`); the Editor tools `CharacterPrefabBuilder.CreateAndSaveDaisPrefab`, `CharacterSelectDaisBuilder`, `DaisBodyWiring`.
  - `CHANGELOG.md` [0.7.0] lines (versioning phase, expected).

---

## 1. Verification Summary

### Overall Status

✅ PASS (after fix pass v2.1)

### Summary

Fix pass v2.1 (2026-11-06): Findings #1–#2 fixed by /webkit-fix and confirmed by their own scenarios (EditMode 422/422 under `-nographics`, PlayMode 121/121).

The implementation follows spec v1.2 closely: 27 of the 28 live acceptance criteria are met, and both v1.1 fixes still hold. Two required fixes stand before merge:

- **Finding #1:** the empty-roster popup draws *under* the roster, so its backdrop does not block the roster's controls.
- **Finding #2:** the v1 #3 GPU guard broke `DaisControllerTests.UseDaisBodies_…` under `-nographics`, the project runner's default EditMode mode.

The spec also carried three stale phrases. They are corrected as Case 1 (§7).

---

## 2. Specification Compliance

| Specification Area | Status | Notes |
| --- | --- | --- |
| Scope | PASS | Everything Included exists: the re-laid prefabs; ten slots in pages of five; the currency bar and name panel; the header actions; the dais; the action row; the status line; the empty account's popup; the `CharacterPreview` layer; the art in place (D-24). Nothing Not Included was built: Create / Delete / Change Faction / Settings are non-interactable (`CharacterSelectScreen.cs:349`, `DisableUntilImplemented`); there is no Back on the roster, no drag rotation, and no action on "Empty Slot" (no `Selectable`). |
| User Flow | PASS (fixed: Finding #1) | Flow 1 (steps 1–4 and all four failure paths) and Flow 3 hold. Flow 2 step 1 says the popup is "over the roster", but it draws beneath it (Finding #1). |
| Functional Requirements | PASS (fixed: Finding #1) | FR-01, FR-02, FR-03, FR-05, FR-06, FR-07, FR-09 and FR-10 are met at source and by tests. FR-08's "opens over the roster" is not (Finding #1). FR-04 is retired. |
| Non-functional Requirements | PASS | NFR-01: no banned sprite; TP / DP "0" only by D-21. NFR-02: camera off while hidden; 1920 × 1280 asset texture with no mips; no per-frame script. NFR-03: AC-13. NFR-04: sprite swaps only. NFR-05: the guard at `CharacterDaisPreview.cs:105`. NFR-06: `CharacterSelectScreen_EveryControlMeetsTheTouchMinimum` green. |
| Technical Design | PASS | Every §8 component exists with the stated status. The preview rig matches field by field, read from `CharacterSelect.unity`: `PreviewCamera` clear flags 2 (Solid Color), background RGBA (0, 0, 0, 0), culling mask 256 (`1 << 8`), URP `m_RenderPostProcessing` 0, disabled at load; `KeyLight`, `RimLight` and `FillLight` masks 256; 16 bodies inactive on layer 8 (`TheCharacterSelectScene_AuthorsTheDais`). The §8 `CharacterActions.prefab` row still quotes `activeLabelColor` RGB (1, 1, 1): a stale spec phrase, corrected in §7. |
| Acceptance Criteria | PASS (fixed: Finding #1) | 28/28 met (AC-08, AC-09 and AC-16 retired); AC-18 was partial (Finding #1). Met by trace or inspection where no test asserts the literal clause: AC-13's 20 cycles, AC-15's "0 enter requests", AC-22, AC-28's clicks (Improvement #1); AC-21 by the sprite references and each image viewed. |
| Edge Cases | PASS | EC-01 (AC-03); EC-02 (AC-01, AC-15, AC-18 aside); EC-03 (ClearSlots / ClearRows); EC-04 (AC-23); EC-05 (AC-14). EC-06: entering is locked (AC-30), and an edit's popup draws after `CharacterSelection` (`CharacterSelectionUI.prefab:456-457`) with a full-screen raycast backdrop (`Popup.prefab` root, `m_RaycastTarget: 1`). EC-07 (AC-31). |
| Security Requirements | PASS | §13: no token or PII on screen; no painted values (AC-20, AC-21); one request in flight (`_busy`, `CharacterSelectScreen.cs:222`, `:606`); enter uses a server-listed id. |

**Acceptance criteria, one by one**

| AC | Result | Evidence |
| --- | --- | --- |
| AC-01 | MET | `TheEmptyRoster_OpensThePopup_WhoseButtonReturnsToTheServers` (0 slots, 5 active plates); `OneEmptySlotIsAuthored_AndTheColumnShowsFive` |
| AC-02 | MET | `RosterCards_SitExactlyOnTheEmptySlots`; `TheRoster_PagesTenSlots_FiveAtATime` ("1 / 2"); `TheReadyPlate_IsBronzeUntilACardIsTapped_ThenGold`; `ClearSelection` hides the dais (`CharacterSelectScreen.cs:420-432`) |
| AC-03 | MET | `TheRoster_PagesTenSlots_FiveAtATime` ("Showing 10 of 12 characters", same rule); `ARosterLongerThanTheColumn_ShowsTheFirstCardsOnly`; `CharacterSelectScreen.cs:325` |
| AC-04 | MET | `CharacterSidePanel.prefab` `emptySlotTemplate` (`:92`): `Image` with `m_RaycastTarget: 0`, an aspect fitter, no `Selectable`, no children; clones copy it |
| AC-05 | MET | `RosterCard_ShowsTheLevelItWasGivenAndPlaceholdersForTheRest`; the frame's authored sprite is `TA_2D_Roster_Card_Empty` (guid `028a77ca…`); `CharacterSlotView.cs:70-73` |
| AC-06 | MET | `Bind_ACharacterWithoutPoints_ShowsZero`; `CharacterSidePanelView.cs:112-131` |
| AC-07 | MET | `Bind_WithNothing_ShowsZeroPoints_AndNoNameOrTitle`; the empty-roster test asserts "0" / "0" and no name |
| AC-10 | MET | `CharacterDaisPreviewTests` (22/22); `TheCharacterSelectScene_AuthorsTheDais` |
| AC-11 | MET | `ClearSelection` → `dais.Hide()` (`:423`) on arrival and with 0 characters |
| AC-12 | MET | `ShowServers` → `dais.Hide()` (`CharacterSelectScreen.cs:120`); `CharacterSelectionLayoutTests` "server selection shows no character" |
| AC-13 | MET | `ShowingTheRosterTwice_LeavesOnlyTheNewCards` (2 cycles). Every cycle starts by deactivating and destroying the last page's cards (`CharacterSelectionView.cs:80-91`), and `ActivateOnly` keeps one body; 20 cycles are not run (Improvement #1) |
| AC-14 | MET | `TheReadyButton_IsAnEnterRealmPlate`; `PlateButtonTests` 5/5; `TheReadyPlate_IsBronzeUntilACardIsTapped_ThenGold` (gold plate, `LoginAccentBright`). The label renders "ENTER REALM", the owner's text (§7 corrects the spec's case) |
| AC-15 | MET | Bronze plate and dark-brown label asserted. "0 enter requests": the Ready listener enters only with `_selectedCharacterId.HasValue` (`:336`), which `ClearSelection` nulls; no test invokes it (Improvement #1) |
| AC-17 | MET | `ScreenTouchTargetTests.CharacterSelectScreen_EveryControlMeetsTheTouchMinimum` green |
| AC-18 | MET (fixed: Finding #1) | Status "No characters", Enter Realm bronze and non-interactable, and the popup open are all asserted. But the popup is not *over* the roster: Finding #1 |
| AC-19 | MET | The empty-roster test: the button closes the popup and server selection shows; `ShowServers` hides the dais (`:120`) |
| AC-20 | MET | `NoBannedSpriteIsReferenced` |
| AC-21 | MET | References: `CharacterSidePanel.prefab` → `TA_2D_Roster_TopPills`, `TA_2D_Header_Panel`, `TA_2D_CharacterSlot_Card_Empty`; `CharacterSlot.prefab` → the six class cards and `TA_2D_Roster_Card_Empty`. Viewed this run: `Header_Panel` and the six class cards, field names only; TopPills, Card_Empty and CharacterSlot_Card_Empty were viewed for D-24 the same day. `RosterCard_WearsItsClassCard` (12 cases) |
| AC-22 | MET | Nothing managed runs per frame on the stage: `TheDaisScripts_RunNothingPerFrame` (`CharacterDaisPreview`, `WeaponMount`); the 16 `_Dais.controller`s have no `StateMachineBehaviour`; their 32 clips have no animation events. The literal 120-frame `Is.Not.AllocatingGCMemory()` test was not written (Improvement #1) |
| AC-23 | MET | `Show_WithoutAGraphicsDevice_KeepsTheDaisHidden`; `AnUnknownRace_HidesTheDais` (2 cases) |
| AC-24 | MET | `TheRoster_PagesTenSlots_FiveAtATime`; `ShowPage_NumbersThePage_AndTurnsOffTheButtonThatLeadsNowhere` |
| AC-25 | MET | `ClassName_FollowsTheFactionOfTheFamily`, `OnlineTime_ShowsItsTwoLargestUnits`, `MapNames_ComeFromTheTable_ElseTheIdIsShown` |
| AC-26 | MET | `Show_ABow_IsCarriedInTheLeftHand`, `Show_ACrossbow_IsCarriedInTheLeftHand`, `Show_ADualWeapon_FillsBothHands_AndAnyOtherOnlyTheRight`; `CharacterDaisPreview.cs:159` |
| AC-27 | MET | `Show_PlaysThatRacesSelectPose`; `DaisControllerTests` select → stance (4/5 green; the failure is Finding #2's, not the pose) |
| AC-28 | MET | `TheHeaderActions_AreWired_AndScaleWithTheHeader` (children of `TopHeader`). The clicks are traced: `WireHeaderActions` (`:498-503`) wires ChangeName / Title / NameColor to `OpenRename` / `OpenTitle` / `OpenNameColor`, which open "CHANGE NAME" (`:518`), "TITLE" (`:533`) and the colour popup for the name (`:550`), and return when nothing is selected (`:517`, `:532`). No test clicks them (Improvement #1) |
| AC-29 | MET | `Bind_ACharacterWithoutPoints_ShowsZero`, `Bind_ShowsTheValues_TheArtPaintsTheFieldNames` |
| AC-30 | MET | `CharacterEditTests.ARequestInFlight_LocksThePageBarCardsAndReady` (entering, per the D-25 wording) |
| AC-31 | MET | `TheRoster_PagesTenSlots_FiveAtATime` (3 characters, Next → 0 cards, Enter Realm kept) |

---

## 3. Findings

### BLOCKER

None.

### REQUIRED FIX

#### Finding #1

- **Category:** REQUIRED FIX
- **Location:** `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab:452-457` (the root's `m_Children`: `EmptyRosterPopup` is entry 2, at `:453`; `CharacterSelection` is entry 4, at `:455`)
- **Specification Reference:** §6 FR-08 ("`EmptyRosterPopup` opens over the roster"); §5 Flow 2 step 1; §10 AC-18
- **Problem:**
  - Since v1.2, an empty account sees the roster (`CharacterSelection` active, `CharacterSelectScreen.cs:284-290`) with the popup open. The popup is an earlier sibling in the same canvas, and neither `EmptyRosterPopup.prefab` nor `Popup.prefab` has a nested `Canvas`, so it draws **beneath** the roster and is raycast after it.
  - Its 75 % dark full-screen backdrop therefore dims only the background. The side column, page bar, header actions, logo and action row draw over it, undimmed, and take taps.
  - Failure scenario: 0 characters → popup open → tap Next → the page turns to "2 / 2" behind an open modal.
- **Expected:** The popup lies over the roster: its backdrop covers the roster and receives every tap except the popup's own button.
- **Actual:**
  - The roster sits over the popup's backdrop. The card and its button are still visible and clickable, but only because nothing in `CharacterSelection` overlaps the centre: the dais `RawImage` is hidden for an empty account and doesn't raycast.
  - `TheEmptyRoster_OpensThePopup_WhoseButtonReturnsToTheServers` passes because `onClick.Invoke()` ignores draw order.
  - The edit popups do not have this problem: they come after `CharacterSelection` (`:456-457`).
- **Required Action:**
  - In `CharacterSelectionUI.prefab`, move the `EmptyRosterPopup` instance after `CharacterSelection` among the root's children, for example directly before `TextEntryPopup`. Do it in the Editor (drag in the Hierarchy) or by moving its `m_Children` entry; it changes no value the owner set.
  - Add a regression test to `ScreenPrefabTests`: in `CharacterSelectionUI.prefab`, `EmptyRosterPopup`'s sibling index is greater than `CharacterSelection`'s. It fails on the current prefab.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: `EmptyRosterPopup` moved after `CharacterSelection` among the screen root's children (`CharacterSelectionUI.prefab:452-457`, now 4th of 6, before `TextEntryPopup`; no other value changed). Test: `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs:257` `EveryCharacterSelectPopup_DrawsOverTheRoster` (failed before: "EmptyRosterPopup must come after the roster … Expected: greater than 3 But was: 1"; passes now).

#### Finding #2

- **Category:** REQUIRED FIX
- **Location:** `Assets/Tests/EditMode/Art/DaisControllerTests.cs:130-157` (`UseDaisBodies_SwitchesEachBodyInstanceToItsDaisPrefab_AndIsIdempotent`, the `preview.Show(1)` at `:151`)
- **Specification Reference:** §14 Review findings, verify v1 #3 ("tests that need [the dais] shown stand in for a device through the internal `GraphicsAvailable` seam, so `-nographics` runs still cover them"); §12 test command; plan TASK-10 Done When ("both suite commands report no failure")
- **Problem:** v1 #3's fix (`CharacterDaisPreview.cs:105`) hides the dais without a graphics device. This test calls `Show` without the stand-in, so under `-nographics` `ShownModel` stays null.
- **Expected:** The EditMode suite is green in every mode the project runs it, including `tools/run-tests.ps1`'s default `-nographics` (`run-tests.ps1:228`).
- **Actual:** EditMode under `-nographics`: 420/421. `Expected: same as <Elf> But was: null` at `DaisControllerTests.cs:152`. Re-run with a graphics device (`-testFilter ShaiyaMobile.Tests.EditMode.Art.DaisControllerTests`, no `-nographics`): 5/5 green, so the guard is what fails it, not the body switch.
- **Required Action:** In `DaisControllerTests`, stand in for a device as `CharacterDaisPreviewTests` does: save `CharacterDaisPreview.GraphicsAvailable`, set it to `() => true` in `[SetUp]`, and restore it in `[TearDown]`. The fixture is in `Tests.EditMode`, which `AssemblyInfo.cs` already admits to the internal seam. Then run `DaisControllerTests` with `-nographics` (red before, green after) and the full EditMode suite with `-nographics`.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: `DaisControllerTests` stands in for a graphics device in `[SetUp]` and restores the seam in `[TearDown]` (`DaisControllerTests.cs:25`, `:32-33`, `:56`). Test: `Assets/Tests/EditMode/Art/DaisControllerTests.cs` `UseDaisBodies_SwitchesEachBodyInstanceToItsDaisPrefab_AndIsIdempotent` under `-nographics` (failed in this run's suite: "Expected: same as <Elf> But was: null"; passes now, EditMode 422/422 under `-nographics`).

### IMPROVEMENT

#### Improvement #1

- **Area:** Test coverage of four AC clauses (carried, narrowed, from v1 Improvement #1)
- **Current Situation:** These clauses are met at source but have no literal test:
  - AC-13's 20 cycles (2 are tested);
  - AC-15's "`ReadyButton.onClick` → 0 character-enter requests";
  - AC-22's 120-frame `Is.Not.AllocatingGCMemory()` (a structural test stands in);
  - AC-28's clicks on ChangeName / Title / NameColor (only their placement is tested).

  Plan §8 names `ScreenPrefabRuntimeTests.TheDais_AllocatesNothingPerFrame` for AC-22, but no test by that name exists. v1's AC-18 / AC-19 gap is closed.
- **Suggestion:** Extend `ScreenPrefabRuntimeTests`:
  - invoke `ReadyButton.onClick` with nothing selected, and assert the `FakeShaiyaServer` sees no `EnterCharacterRequest`;
  - click the three header buttons with and without a selection;
  - loop `ShowCharacters` → tap → `ShowServers` 20 times.

  Then let `/webkit-specify T00017 --plan` point AC-22's walk row at `TheDaisScripts_RunNothingPerFrame`.
- **Reason:** Each clause holds today only by reading the code. A regression in the Ready guard or the header wiring would pass the suite.
- **Resolution:** Open

#### Improvement #2

- **Area:** Stale doc comments
- **Current Situation:** `PlateButton.cs:12` says "T00017 D-22: white on gold", and `PlateButtonTests.cs:13` says "gold with a white label". D-22's Minor of 2026-11-06 made the label `CardPalette.LoginAccentBright`. v1's Improvement #2 (`CharacterSelectScreen.cs` "first three" comment) is gone.
- **Suggestion:** Say "the gold family's highlight, `LoginAccentBright`" in both.
- **Reason:** The next reader would take white as the rule and "fix" the prefab back.
- **Resolution:** Open

### OUT OF SCOPE

#### Suggestion #1

- **Suggestion:** Settle the server's real per-realm character limit (T00007 Q-05), which A-02 and the ten-slot choice depend on (carried from v1).
- **Reason Not Included:** A server fact, not this ticket's to decide.
- **Future Consideration:** T00007.

#### Suggestion #2

- **Suggestion:** Investigate `InputAllocationTests.CodeReview06_NewControlsTappedRepeatedly_AllocateZeroBytesPerFrame`.
  - It failed in this run's PlayMode suite ("Tapping Potion_4 allocated GC memory on frame 289").
  - It failed again when re-run alone, on a different control and frame ("Slot_6 … frame 67").
  - It passed in the previous full run (PlayMode 121/121).
- **Reason Not Included:** No HUD or Input file is in T00017's part of the branch (`git diff --name-only origin/T00005...HEAD` plus the uncommitted files). The changing control and frame point at an intermittent allocation in the HUD path, or at the measurement itself, not at the roster.
- **Future Consideration:** `/webkit-investigate Assets/Tests/PlayMode/Input/InputAllocationTests.cs` as its own ticket (it guards the HUD's AC-17 from an earlier ticket).

---

## 4. Security Review

| Check | Status |
| --- | --- |
| Authentication | PASS — the roster appears only after T00005's authenticated server entry; nothing changed there |
| Authorization | PASS — N/A server side (client screen); Create / Delete stay non-interactable before T00007 (AC-14) |
| Input Validation | PASS — the list is displayed as received and capped at 10 (`:325`); an unknown race / job / weapon falls back or hides (`CharacterDaisPreview.cs:111-118`, `:169-171`) |
| Data Exposure | PASS — no token or PII on screen; no art paints a value (AC-20, AC-21); "0" only for unknown TP / DP (D-21, AC-29) |
| API Security | PASS — one request in flight (`_busy`); the enter request uses an id from the server's own list |

**Issues:** No security issues found.

---

## 5. Performance Review

| Check | Status |
| --- | --- |
| Database Queries | PASS — N/A: the screen reads only the character list it is given |
| API Performance | PASS — no new request; Prev / Next and the dais make no call |
| Frontend Performance | PASS — the preview camera is disabled unless a card is tapped (`Show` / `Hide`); no managed per-frame work on the stage (AC-22) |
| Resource Usage | PASS — `CharacterPreview.renderTexture` is a 1920 × 1280 asset without mipmaps, never created at runtime; the 16 slim `_Dais` controllers hold two clips each; at most one body active (`ActivateOnly`) |

**Issues:** No performance concerns found. (Improvement #1 covers AC-22's missing literal test.)

---

## 6. Testing Review

### Existing Tests

- **Status:** failing, 1 + 1:
  - **EditMode** (`Unity -batchmode -nographics -projectPath shaiya-mobile-T00017 -runTests -testPlatform EditMode`): 420/421. The failure is `DaisControllerTests.UseDaisBodies_…` (Finding #2).
  - **PlayMode** (same, `-testPlatform PlayMode`, graphics device on): 120/121. The failure is `InputAllocationTests.CodeReview06_NewControlsTappedRepeatedly_AllocateZeroBytesPerFrame` ("Tapping Potion_4 allocated GC memory on frame 289"). Re-run alone: it fails again, on Slot_6 at frame 67. No HUD or Input file is in T00017's part, so it is not this ticket's (Suggestion #2).
  - The fixtures this ticket's ACs rest on are green: `CharacterDaisPreviewTests` 22/22, `CharacterSelectionLayoutTests` 31/31, `CharacterSidePanelTests` 33/33, `PlateButtonTests` 5/5, `RosterAndHeaderActionTests` 38/38, `ScreenPrefabTests` 56/56, `CharacterPrefabBudgetTests` 3/3, `ScreenPrefabRuntimeTests` 10/10, `CharacterEditTests` 7/7, `LoginFlowTests` 13/13, `SessionManagerWiringTests` 3/3, `ScreenTouchTargetTests` 2/2.
- **Implemented:** YES
- **Coverage:** Every live AC has a named test, or a trace or inspection recorded in §2. The literal clauses without a test are in Improvement #1. AC-18's draw order has no test (Finding #1 adds one).

### Manual Verification

| Scenario | Expected | Result | Status |
| --- | --- | --- | --- |
| AC-21 / D-24: view each sprite the roster references | Field names or "Empty Slot" only | `Header_Panel`: "Name:", "Title:"; six class cards: "Level:", "Class:", "Online time:", "Location:" plus class icons; TopPills, `Roster_Card_Empty`, `CharacterSlot_Card_Empty` viewed for D-24 the same day | PASS |
| AC-18: sibling order in `CharacterSelectionUI.prefab` | Popup over the roster | `EmptyRosterPopup` (`:453`) precedes `CharacterSelection` (`:455`); no nested canvas | FAIL (Finding #1) |
| EC-06, edit half: draw order and backdrop of the edit popups | Over the roster; full-screen raycast backdrop | `TextEntryPopup` / `NameColorPopup` follow `CharacterSelection` (`:456-457`); `Popup.prefab` root stretched 0–1 with `m_RaycastTarget: 1`, colour alpha 0.75 | PASS |
| FR-05 rig: preview camera and lights in `CharacterSelect.unity` | Solid Color RGBA (0,0,0,0), mask `1 << 8`, post-processing off | As expected (§2 Technical Design) | PASS |
| MT-01 / MT-02: Figma side by side | — | Waived by the owner (spec §16, 2026-11-06) | Not run — waived |
| MT-03: notched phone, landscape | Column, page bar and header inside the safe area | No device in this run; AC-17's automated check is green | Not run — no device |

---

## 7. Specification Impact Decision

### SPEC UPDATE REQUIRED

**Reason:** Case 1, a specification error: three phrases contradict the spec's own decisions or the owner's authored prefab. No requirement moves.

**Changed Sections:**

- §8 Frontend, `CharacterActions.prefab` row — it quotes `activeLabelColor` RGB (1, 1, 1). D-22's Minor of 2026-11-06, FR-06 and AC-14 make it `CardPalette.LoginAccentBright`, RGB (1, 0.90, 0.60); that Minor's Changed Sections missed §8.
- §6 FR-06, §8 the same row, §10 AC-14, §15 D-22 — the label is quoted as "Enter Realm". The owner authored "ENTER REALM" (`CharacterSelectionUI.prefab:757`, override from 2026-11-05 `40c9fd3`; base `CharacterActions.prefab:188`), and the owner's Editor values stand. The trailing newline in the override draws nothing: the label aligns to its geometry, `m_VerticalAlignment: 4096`. The text is stated as "ENTER REALM", compared trimmed.
- §8 Layout, Name panel row — "rank stars left of the title". D-13 replaced the stars (D-09) with the kill-rank badge.

**Applied:** Yes — spec §16 Minor row 2026-11-06; plan unaffected (no unticked task cites these phrases; TASK-14 already uses `LoginAccentBright`)

---

## 8. Final Recommendation

### READY FOR MERGE

**Conditions:**

- No blockers
- No required fixes (Findings #1–#2 fixed in fix pass v2.1)

<!-- Run history -->
- v1 — 2026-11-06 — initial full run against spec v1.1 at `origin/T00017` (`b00c83f`), read without checkout; tests not run (Editor holds the project lock); 5/23 AC met, 3 partial, 10 not met, 2 unverified, 3 superseded; 4 REQUIRED FIX (popup, Enter Realm plate, GPU guard, spec stale vs six owner decisions), 2 IMPROVEMENT, 1 OUT OF SCOPE; Case 1 corrections applied to FR-01/03/04/07/09 and AC-06–09/16/20, plan rev 3 — ⚠ PASS WITH FIXES
- v1.1 — 2026-11-06 — fix pass by /webkit-fix on branch `T00017` (worktree `shaiya-mobile-T00017`, after merging `T00005` as `9ab2cf5`): #2 Enter Realm `PlateButton` + `Sync` and #3 GPU guard fixed, each with a regression test that failed before; #1 and #4 already resolved by spec v1.2; EditMode 413/413, PlayMode 120/120, dais subset under `-nographics` 23/23 — ✅ PASS (2 AC pending manual check)
- v2 — 2026-11-06 — full run against spec v1.2 (Approved) on branch `T00017` (worktree, `9ab2cf5` + uncommitted); EditMode 420/421 (`-nographics`), PlayMode 120/121 (HUD `InputAllocationTests`, intermittent, not this ticket's); 27/28 AC met (AC-18 partial); 2 REQUIRED FIX (empty-roster popup under the roster; `DaisControllerTests` without the GPU stand-in), 2 IMPROVEMENT, 2 OUT OF SCOPE; Case 1 wording corrections (§8 label colour, "ENTER REALM", rank badge) — ⚠ PASS WITH FIXES
