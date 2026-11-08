# Webkit Verification Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | R00001 (shaiya-mobile) |
| Branch | `R00001` — **merged**. PR #6 (`cbaf953`); `refs/heads/R00001`, `origin/R00001` and `origin/main` all resolve to `2301c6c`. Working tree carries the uncommitted investigation fix-pass 1 change to `InputAllocationTests.cs`, plus Editor re-serialization of 4 settings assets |
| Specification File | [spec.md](./spec.md) — version 1.2, status Done |
| Verification Date | 2026-11-08 |
| Verification Run | v5 — full re-grade against spec 1.2 on `2301c6c`, the first run since R00001 merged and since the `InputAllocationTests` nondeterminism was characterised ([investigation.md](./investigation.md) v4, open). Supersedes v4's AC-17 result |

**Implementation Scope**

- **Frontend:**
  - `Assets/Scripts/Input/CombatActionWheel.cs`, `MobileInputManager.cs`, `UtilityAction.cs`.
  - `Assets/Scripts/UI/Hud/SideUtilityBar.cs`, `QuickPotionBar.cs`, `StatusHud.cs`; `Assets/Scripts/UI/CardPalette.cs`.
  - 12 prefabs (2 new) and `Bootstrap.unity`.
- **Backend:** None — the Shaiya server is not touched.
- **Database:** None — nothing persisted.
- **Other:**
  - Editor builders `ScaffoldBuilder.cs`, `HudStyleBuilder.cs`, `CardUIPrefabBuilder.cs`.
  - `Input.asmdef` (+TMP), `UI.asmdef` (+Input).
  - `ProjectSettings.asset` (0.4.0, build 4) and `CHANGELOG.md`.
  - Tests: 3 EditMode Input files, 4 new EditMode UI files; `TouchFlowTests`, `TouchTargetTests`, `InputAllocationTests`, `HudAllocationTests` extended.

**State of the code since verify v4.** R00001's production files are **byte-identical to the merge commit**: `git diff cbaf953 2301c6c` over `Assets/Scripts/Input/`, `Assets/Scripts/UI/Hud/`, `Assets/Editor/`, `Assets/Prefabs/UI/Hud/`, `CombatActionWheel.prefab`, `HUDCanvas.prefab` and `Bootstrap.unity` is empty. Three R00001-adjacent files moved afterwards, all from later tickets:

| File | Change | Effect on R00001 |
| --- | --- | --- |
| `Assets/Scripts/UI/CardPalette.cs` | +57 (login/character-select tokens) | None. Every R00001 token is unchanged and still in `LabelBearingSurfaces`; the §14 contrast invariant holds (`EveryLabelBearingSurface_MeetsWcagAa` passes) |
| `Assets/Tests/EditMode/UI/HudDesignTests.cs` | +13 | Adds `PortraitFrame_KeepsItsRoundFrameSprite`, a guard after a T00005 builder re-run cleared R00001's portrait-frame sprite. Protects FR-07 |
| `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` | +116 / −31 | T00003's AC-18 budget, not R00001's AC-18. Out of this spec's scope |

---

## 1. Verification Summary

### Overall Status

✅ PASS (1 AC pending manual check)

### Summary

R00001 implements spec 1.2 as approved, and the whole suite is green: **EditMode 444/444, PlayMode 154/157 (3 skipped, all T00018 demo-server walks)**.

- **20 of 21 acceptance criteria are MET**, each re-derived from source or a named passing test rather than carried over from v4.
- **AC-17 drops from MET to UNVERIFIED.** Its only evidence is `InputAllocationTests`, which [investigation.md](./investigation.md) v4 records as nondeterministic with an **unexplained** cause: two candidate mechanisms were proposed and the second was refuted by its own probe. The fixture passed in this run, but a pass from a measurement that fails roughly one run in three on unchanged code does not establish a zero-allocation budget. No allocation defect is shown either — the criterion is simply not decidable with the present tooling.
- **No BLOCKER and no REQUIRED FIX.** Nothing in the shipped behaviour is wrong.
- **One Case 1 spec error found and corrected** (§7): §15 A-03 gave the outer-arc step as 25° while §8 and the shipped default are both 28°.
- **One correction to the open investigation's scope:** it reports R00001's AC-15 as unverified alongside AC-17. That is an ID collision, not a gap — see §2.

---

## 2. Specification Compliance

| Specification Area | Status | Notes |
| --- | --- | --- |
| Scope | PASS | Every Included item exists. Nothing from Not Included was built: no live target/map data, no Skill/Quest/Settings cards, no EXP bar, no clock or chat. The §14 do-not-change list was respected — `git diff` over `Assets/Scripts/Data/`, `Assets/Scripts/UI/Cards/`, `Assets/Scripts/Core/`, `VirtualJoystick.cs` and `SafeAreaAdapter.cs` across R00001's own range is empty |
| User Flow | PASS | Flow 1 slots 0–8 with the out-of-range path rejected and logged (`CombatActionWheel.cs:700-711`); Flow 2 page cycle (`:719-736`) with `SetSkillPage` rejecting out-of-range (`MobileInputManager.cs:152-162`); Flow 3 toggle (`:167-171`) and the joystick cancel (`:116-128`) with the AUTO repaint (`CombatActionWheel.cs:532-535`); Flow 4 potion 0–7 and utilities by caption |
| Functional Requirements | PASS | FR-01 `SlotCount = 9`, `InnerSlotCount = 4`, pure dual-arc function (`CombatActionWheel.cs:19, 24, 384-394`). FR-02 `PageCount = 3`, page-local slot index (`:29, 719-736`). FR-03 per-(page, slot) storage, clamped, rewritten on page change (`:137, 235-250`). FR-04 cancel only when `m_AutoAttackEnabled && input != Vector2.zero`, state cleared before the single event (`MobileInputManager.cs:123-127`). FR-05 enum in `Input`, bar in `UI` (`UtilityAction.cs:7-20`). FR-06 8 slots, portrait positions from the bar's own rect, dimmed zero (`QuickPotionBar.cs:110-116, 229-258`). FR-07 level via cached char buffer (`StatusHud.cs:325-356`). FR-08 UGUI buttons, sizes and clearances. FR-09 all 11 top-HUD fields; Skill/Quest/Set log only (`StatusHud.cs:184-197`) |
| Non-functional Requirements | PASS, except NFR-02 | NFR-01 no network or storage. **NFR-02 shares AC-17's status: not decidable with the present fixture** — no allocation was observed, and none can be ruled out. Reading the tap path finds no allocating call. NFR-03 counts are constants. NFR-04 `ComputeSlotPosition` kept beside the new function (`:359`). NFR-05 bind is remove-then-add with cached delegates and the highlight is refreshed from state, so label and state cannot drift (`:563-597, 739-751`) |
| Technical Design | PASS | §8 event contract matches member for member. D-05/D-08: Auto state and page live in the manager; the wheel subscribes in `Start` and unsubscribes from the manager it captured (`CombatActionWheel.cs:495-529`). Layout defaults equal the prefab (`ComponentDefaults_MatchThePrefab`, `Prefab_UsesTheSpecRadiiAndInnerStep`). Cooldown array is `float[27]` as the §8 state table says (`:137`) |
| Acceptance Criteria | PASS with 1 unverified | 20/21 MET; AC-17 UNVERIFIED (below) |
| Edge Cases | PASS | EC-01 `RaisePageCycle_DoubleTap_LabelFollowsPage`. EC-02 no cooldown gate in `RaiseActionSlot`. EC-03 `AC12_PointerReleasedOutsideSlot_RaisesNothing`. EC-04 `SideUtilityBar_WithoutManager_DoesNotThrow`; the wheel falls back to its own page when the manager is null (`:723-724`). EC-05 `R00001_MirrorForLeftHand_RelocatesTheUtilityBar`. EC-06 portrait clearance asserted. EC-07 nothing clears Auto on focus loss. EC-08 `TargetFrame_WhenAssigned_…`, `MinimapFrame_WhenAssigned_…`. EC-09 `SetMoveInput_AutoTurnedOnWhileMoving_IsCancelledOnTheNextMovingFrame` |
| Security Requirements | PASS | §13 ranges enforced and logged; nothing stored or sent |

**Acceptance criteria**

| AC | Result | Evidence |
| --- | --- | --- |
| AC-01 | MET | `ComputeDualArc_InnerSlotsSitAtInnerRadius`; geometry re-derived from `CombatActionWheel.cs:504-513` |
| AC-02 | MET | `ComputeDualArc_OuterSlotsSitAtOuterRadius` |
| AC-03 | MET | `ComputeDualArc_MirroredNegatesXAndPreservesY`; mirrored x = −(center.x + cos·r), y untouched |
| AC-04 | MET | `RaisePageCycle_AdvancesZeroOneTwoZeroWithLabels` |
| AC-05 | MET | same test, page 2 → 0 |
| AC-06 | MET | `RaiseActionSlot_OnPageTwo_StaysPageLocal` |
| AC-07 | MET | `SetCooldown_StoredOnAnotherPage_AppearsWhenPageChanges`; `ShowPage` rewrites overlays in the same call (`:752-766`) |
| AC-08 | MET | `SetCooldown_InvalidPage_LogsOneWarningAndChangesNothing`, `SetCooldown_InvalidSlot_DoesNotThrowOrModify` |
| AC-09 | MET | `RaiseAutoAttackToggle_FlipsStateAndRaisesOncePerTap` |
| AC-10 | MET | `SetMoveInput_NonZero_CancelsAutoAttackOnce` + `Spec12_AC10_JoystickCancel_ResetsTheAutoHighlight` |
| AC-11 | MET | `SideUtilityBar_EachButtonRaisesItsActionOnce`, `SideUtilityBarPrefab_EachCaptionedButtonRaisesItsOwnAction` (guards the caption↔enum order of verify v1 #1) |
| AC-12 | MET | `QuickPotionBar_SlotTwoRaisesQuickSlotTwoOnce` |
| AC-13 | MET | `QuickPotionBar_ZeroCount_ShowsZeroAndDimsLabel`; alpha 0.7 at count 0 (`QuickPotionBar.cs:252-256`) |
| AC-14 | MET | `StateChanged_WritesProviderLevelIntoLabel` |
| AC-15 | MET | `AC22_SC04_TouchTargetSizesAndMargins_MeetAccessibilityStandards` — attack ≥ 72 dp, every other control ≥ 48 dp, at the spec's own reference device (2340 × 1080 @ 400 dpi, `TouchTargetTests.cs:18-20`) |
| AC-16 | MET | `R00001_WheelUtilityAndPotionBars_ClearEdgesAndEachOtherInBothOrientations` (30 dp edges, 8 dp gaps), `ComputeDualArc_NoTwoControlsCloserThanEightDp` |
| AC-17 | **UNVERIFIED** | `CodeReview06_NewControlsTappedRepeatedly_AllocateZeroBytesPerFrame` and `AC17_PageBadgeTappedRepeatedly_…` both passed in this run, but the fixture is a known-nondeterministic measurement with an unexplained cause (investigation v4 §9, open). A pass does not establish the budget and a failure would not disprove it. Closing check in §6 |
| AC-18 | MET | `R00001_AC18_CardModalOpen_BlocksTheNewControls` |
| AC-19 | MET | `StatusHudPrefab_WiresEveryTopHudReference`, `TopHud_Landscape16x9_KeepsTheMenuOffTheTargetFrame`, `SC04_AC23_TouchTargetAudit_ShippedCardsMeet48dpWith8dpMargin` |
| AC-20 | MET | `QuickPotionBar_ApplyLayout_SwitchesBetweenLandscapeAndPortraitPositions`, plus the portrait half of the clearance test incl. the joystick box |
| AC-21 | MET | `SetMoveInput_Zero_KeepsAutoAttack`, `SetMoveInput_WithAutoOff_RaisesNothing` |

**The investigation's AC-15 claim is an ID collision, not a coverage gap.** [investigation.md](./investigation.md) states that "AC-15 and AC-17 are unverified in both directions". The `AC-15` in `InputAllocationTests` is **T00002's** AC-15 — "joystick held 300 frames → 0 B attributable to the input layer" (`T00002/spec.md:336`) — and those two test methods predate R00001 unchanged (`git show d8076d6:…/InputAllocationTests.cs`). **R00001's** AC-15 is touch size, verified by `TouchTargetTests` and untouched by the allocation nondeterminism. The fixture's exposure in this spec is AC-17, NFR-02 and SC-03 only.

---

## 3. Findings

### BLOCKER

None.

### REQUIRED FIX

None.

### IMPROVEMENT

#### Improvement #1

- **Issue:** Acceptance-criterion IDs are reused across tickets, and the test suite cites them bare. `InputAllocationTests` says `AC-15` (T00002's allocation criterion) while R00001's AC-15 is touch size; `HudAllocationTests` says `AC-18` (T00003's budget) while R00001's AC-18 is modal blocking; `TouchTargetTests` covers R00001's AC-15/AC-16 under the name `AC22_SC04`.
- **Consequence, already realised:** investigation v4's Severity line and §1 both report R00001's AC-15 as unverifiable. It is not. An unqualified ID sent a reader to the wrong criterion in a report that is driving the next piece of work.
- **Location:** `Assets/Tests/PlayMode/Input/InputAllocationTests.cs:18, 98, 147`; `Assets/Tests/PlayMode/UI/HudAllocationTests.cs:77`.
- **Suggested fix:** qualify the ticket in the assertion messages and the fixture docstrings — `T00002 AC-15`, `T00003 AC-18`, `R00001 AC-17`. Message text only; no behaviour changes.
- **Not required because:** it misleads readers, not the code. Every criterion is covered by a passing test.

#### Improvement #2

- **Issue:** The investigation fix-pass 1 work on `InputAllocationTests.cs` (+57/−13: lazy failure messages, constraint resolved once, hoisted control names, and the `TheZeroAllocationCheck_StillFails_WhenSomethingReallyAllocates` guard) is **uncommitted** on a ticket whose branch is already merged, and `git status` shows it alongside unrelated Editor re-serialization of 4 settings assets.
- **Consequence:** the ~12,000-allocations-per-run reduction and the negation guard exist only in this working tree. A clean checkout or a `git checkout --` loses them, and the v5 investigation would start from the noisier fixture.
- **Location:** `Assets/Tests/PlayMode/Input/InputAllocationTests.cs` (working tree).
- **Suggested fix:** commit that file on its own branch, separately from the settings-asset noise.
- **Not required because:** the evidence in this report was produced with the change in place, and committing is the user's call ([git-workflow.md](../../../rules/core/git-workflow.md)).

### OUT OF SCOPE

#### Suggestion #1

- **Suggestion:** `CardPalette.LoginCrystalAccent` is documented as "Measured at 5.87:1 against white label" but is not registered in `LabelBearingSurfaces`, so no test holds it to that figure — the exact shape of investigation v2's `TargetAccent` defect.
- **Reason Not Included:** the token belongs to the character-select work (T00017 / T00018), not to this spec. It currently passes at 5.87:1.
- **Future Consideration:** register it in that ticket, or raise a small follow-up.

#### Suggestion #2

- **Suggestion:** Bind the target frame and minimap to live data; add the Skill, Quest and Settings cards; act on Auto-Attack.
- **Reason Not Included:** spec 1.2 §4 Not Included; the data and execution arrive with T00005 / T00006.
- **Future Consideration:** their own tickets after T00006.

---

## 4. Security Review

| Check | Status |
| --- | --- |
| Authentication | N/A — no accounts or sessions in the client (§13) |
| Authorization | N/A — no roles; the client publishes intents only, the server stays authoritative (§13) |
| Input Validation | PASS — page (`MobileInputManager.cs:154`), quick slot (`:188`), action slot (`CombatActionWheel.cs:702`) and cooldown page/slot (`:237`) are all bounds-checked and logged; fill is `Mathf.Clamp01` (`:243`); `SetMoveInput` reads only the vector it is given |
| Data Exposure | PASS — log lines carry indexes only; no PII, nothing persisted |
| API Security | N/A — no network calls in this ticket |

**Issues:** No security issues found.

**Note on the one unguarded façade entry.** `MobileInputManager.TriggerActionSlot` (`:142-145`) raises without a range check; the check sits at the only caller, `CombatActionWheel.RaiseActionSlot` (`:700-711`), which is the path §8 specifies. Not a finding — the spec places the rule on the published flow, and `TriggerPrimaryAttack` / `TriggerUtility` follow the same façade shape.

---

## 5. Performance Review

| Check | Status |
| --- | --- |
| Database Queries | N/A — no database access |
| API Performance | N/A — no API calls |
| Frontend Performance | PASS on inspection; see the AC-17 caveat. The cancel adds one bool compare to the existing per-frame `SetMoveInput` and raises at most one event per activation (`:123-127`). The tap paths reach an event invoke through bounds checks and cached delegates with no allocating call; the page badge assigns a cached per-page string (`:31-44, 753-759`) and the level and potion labels write through cached char buffers. `StatusHud` and `QuickPotionBar` re-lay out only when the orientation actually flips (`StatusHud.cs:227-233`, `QuickPotionBar.cs:110-116`) |
| Resource Usage | PASS — no rendering-quality or package change rides on this ticket (verify v1 #8 still holds) |

**Issues:** No performance concern found by reading. The measured confirmation for AC-17 / NFR-02 is the open item in §6.

---

## 6. Testing Review

### Existing Tests

- **Status:** passing — **EditMode 444/444; PlayMode 154 passed, 0 failed, 3 skipped, of 157.** Command: `.\tools\run-tests.ps1 -Platform Both -Fast` (Unity 6000.6.7f1, shadow-project runner), run by this verification on 2026-11-08 at `2301c6c` with the uncommitted fixture change in place; elapsed 21:25; results in `.shaiya-mobile-tests/results/`.
- The 3 skipped are `DemoServerFactionWalkTests` (T00018), ignored because no demo server is running. None is R00001's. `-Fast` excludes the ArtPipeline category, which R00001 does not touch.
- The runner exited 1 with zero failures; the non-zero code tracks the ignored tests, not a failure.
- **Implemented:** YES
- **Coverage:** every FR, EC and AC has an automated or prefab-loading test. The one criterion whose test cannot currently be trusted is AC-17.

### Manual Verification

| Scenario | Expected | Result | Status |
| --- | --- | --- | --- |
| **AC-17 / NFR-02 closing check** — Profiler (Deep Profile off), GC Alloc column, in a player or Play Mode: tap every new control (9 slots, Auto, page badge, 4 utility, 8 potion) over ≥ 300 frames and read GC Alloc per frame | 0 B per frame attributable to these controls | — | **Not run.** This is what closes AC-17. The automated fixture cannot close it until investigation v5 explains its nondeterminism |
| MT-01: cycle pages, toggle AUTO, tap each utility and potion button, read the console; then turn AUTO on and drag | Matching events; AUTO turns off and greys on the first drag | — | Not run — needs Play Mode; automated equivalents pass |
| MT-02: repeat with `MirrorForLeftHand` on | Wheel and utility bar on the left | — | Not run — automated equivalent passes |
| MT-03: repeat in portrait; check right-thumb reach to the Auto / Page / utility block | No overlaps; block reachable one-handed | — | Not run — reach needs a person on a device (not an AC) |
| Device Simulator: top HUD at 1080 × 1920 and 1920 × 1080 | No overlaps | — | Not run — layout is test-computed (`HudDesignTests`) |

---

## 7. Specification Impact Decision

### SPEC UPDATE REQUIRED

**Case:** 1 — Specification error (the spec contradicts itself).

**What was wrong:** §15 A-03 recorded the arc steps as "40° / 25°", while §8 Layout defaults and the shipped default both give the outer step as **28°** (`CombatActionWheel.cs:117`, asserted by `ComponentDefaults_MatchThePrefab`). The verify v1 Case 1 correction changed the *inner* step 30° → 40° in both §8 and A-03 but left A-03's outer figure at its pre-correction value. A reader tuning the layout from A-03 would have contradicted the code and §8. `plan.md:101` carries the same stale figures, but it sits inside the **ticked** TASK-03 and was therefore not edited.

**Changed Sections:**

| Section | Reason |
| --- | --- |
| §15 A-03 | Outer-arc step 25° → 28°, to state what §8 and the shipped default already require |
| §16 Change Log | New Minor row under the current version 1.2, recording the correction |

**Applied:** Yes — both edits are in [spec.md](./spec.md) (A-03 at line 398; Change Log row dated 2026-11-08). **Specification Version is unchanged at 1.2**, per the Minor-change rule.

**Plan:** no change needed. The correction documents behaviour that is already built, `plan.md` is Done at 20/20 with no unticked task to amend, and a ticked task is never edited. Plan Revision stays at 4.

**Not a spec change:** AC-17's UNVERIFIED result. The criterion is right; the instrument is unreliable. That is a test-infrastructure defect, owned by [investigation.md](./investigation.md), and it changes no requirement.

---

## 8. Final Recommendation

### READY FOR MERGE

Recorded for completeness — **R00001 is already merged** (PR #6, `cbaf953`), so no merge action is outstanding.

**Conditions:**

- No blockers.
- No required fixes.
- **One criterion is not closed:** AC-17 (with NFR-02 and SC-03) is UNVERIFIED, not failed. Close it with the Profiler check in §6, or by finishing [investigation.md](./investigation.md) v5 — `/webkit-investigate R00001`, whose next experiment is the cross-thread one in its §9. Until then no reliable statement can be made about the zero-allocation budget in either direction, and the `SafeAreaAdapter` `[ExecuteAlways]` justification that cites R00001's AC-17 (`SafeAreaAdapter.cs:9-13`) rests on the same measurement and should be re-tested afterwards.
- Improvements #1 and #2 are optional and touch no shipped behaviour.

<!-- Run history -->
- v1 — 2026-10-31 — 1 BLOCKER (utility buttons wired to the wrong actions), 7 REQUIRED FIX (slot/potion counts, out-of-scope top HUD, 36 dp menu buttons, edge clearance, portrait overlaps, mirror, config) — ❌ FAILED
- v1.1 — 2026-10-31 — fix pass by /webkit-fix: Findings #1, #4–#8 fixed; #2, #3 left for a Case 2 amendment — ⚠ PASS WITH FIXES (after fix pass v1.1)
- v2 — 2026-10-31 — against spec 1.1: no BLOCKER or REQUIRED FIX; 5 improvements; AC-17 manual — ✅ PASS (1 AC pending manual check)
- v3 — 2026-10-31 — against spec 1.1 on `3e09a89`: 20/20 AC, v2 improvements resolved — ✅ PASS
- v4 — 2026-10-31 — against spec 1.2 on `4c5c2c2`: 21/21 AC, no findings, ticket closed; EditMode 112/112, PlayMode 58/58. AC-17 was graded MET on `InputAllocationTests`, which v5 downgrades to UNVERIFIED after investigation v4 — ✅ PASS
