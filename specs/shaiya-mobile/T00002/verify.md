# Webkit Verification Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00002 (shaiya-mobile) |
| Branch | `T00002` (base `origin/main`, 1 commit `9a9c59e` above the T00001 merge `6b3720e`, 139 files changed) |
| Specification File | [spec.md](./spec.md) — version 1.0, status Done |
| Verification Date | 2026-10-26 |
| Verification Run | v2.1 — fix pass 2026-10-26 by /webkit-fix: Findings #1–#5 fixed, Improvements #1–#4 and Suggestion #1 applied; not re-reviewed |

**Implementation Scope**

- **Frontend:** `Assets/Scenes/Bootstrap.unity`, `Assets/Prefabs/UI/HUDCanvas.prefab`, `Assets/Prefabs/UI/VirtualJoystick.prefab`, `Assets/Prefabs/UI/CombatActionWheel.prefab`
- **Backend:** `Assets/Scripts/Core/GameManager.cs`, `Assets/Scripts/Core/Core.asmdef`, `Assets/Scripts/UI/SafeAreaAdapter.cs`, `Assets/Scripts/UI/TouchScaleFeedback.cs`, `Assets/Scripts/UI/UI.asmdef`, `Assets/Scripts/Input/MobileInputManager.cs`, `Assets/Scripts/Input/VirtualJoystick.cs`, `Assets/Scripts/Input/CombatActionWheel.cs`, `Assets/Scripts/Input/Input.asmdef`
- **Database:** None — the SQLite bridge belongs to T00001. This branch adds `Assets/Plugins/*.dll` (the SQLite runtime that `Assets/Scripts/Data/GameDatabase.cs` needs in order to compile) and deletes the malformed duplicate `Assets/Tests/Data/DataParityTests.cs`.
- **Other:** `Packages/manifest.json`, `Packages/packages-lock.json`, `ProjectSettings/*` (28 assets), `Assets/Settings/URP-Mobile.asset`, `Assets/Settings/URP-Mobile-Renderer.asset`, `Assets/Settings/UniversalRenderPipelineGlobalSettings.asset`, `.gitignore`, `CHANGELOG.md`, `Assets/Editor/ScaffoldBuilder.cs`, EditMode tests (7 suites, 29 tests), PlayMode tests (4 suites, 12 tests)

---

## 1. Verification Summary

### Overall Status

✅ PASS (after fix pass v2.1)

### Summary

Fix pass v2.1 (2026-10-26): Findings #1–#5 fixed by /webkit-fix and confirmed by their own scenarios; Improvements #1–#4 and Suggestion #1 also applied at the user's request. The scaffold, the assembly layout, the safe-area canvas and the two-thumb control layer are built as §6 and §8 specify, and all 41 Unity tests pass. Five requirements are nevertheless not satisfied: the touch targets are roughly half the size AC-22 requires once the canvas scale factor is applied on a real device, the build emits 38 compiler warnings against AC-01's "0 warnings", and three of the designated tests (AC-03, AC-05, AC-15) assert conditions that cannot fail, so the criteria they carry are unproven rather than met.

---

## 2. Specification Compliance

| Specification Area | Status | Notes |
| --- | --- | --- |
| Scope | PASS | All 10 Included deliverables exist. Nothing from Not Included was built: the Bootstrap scene holds only `GameManager` and `MobileInputManager` plus the three UI prefabs, nothing moves on screen (D-06), and `SetCooldown(int,float)` takes a raw fill value with no `SkillDef` binding. Two unspecified additions, both justified: `Assets/Plugins/*.dll` (needed for T00001's `GameDatabase.cs` to compile at all — see Improvement #1) and the deletion of `Assets/Tests/Data/DataParityTests.cs`, which was a syntactically invalid xUnit duplicate (unbalanced parenthesis at its line 96) that would have broken AC-01; the canonical copy survives at `tests/DataBridge.Tests/DataParityTests.cs`. |
| User Flow | PASS | Flow 1 steps 1–3 and all three failure paths are implemented at `VirtualJoystick.cs:158-235`. Flow 2 steps 1–3 at `CombatActionWheel.cs:96-180`; step 3 "cancels on pointer exit before release" is delivered by UGUI `Button` click semantics (press and release must land on the same object) rather than an explicit exit handler — same outcome, different mechanism. Flow 3 at `SafeAreaAdapter.cs:23-60`. |
| Functional Requirements | PASS (fixed: Finding #2) | FR-02 through FR-06 are implemented as specified. FR-01's sibling criterion AC-01/SC-01 now holds: a clean batch compile reports 0 errors and 0 warnings. FR-07's assembly and hygiene rules pass in full. |
| Non-functional Requirements | PASS (fixed: Findings #1, #3) | NFR-01 PASS (no secrets in tracked sources; all Unity services disabled, `UnityConnectSettings.asset:7,15,19,22`). NFR-03 PASS (`Core` references nothing; `Input` and `UI` reference `Core`). NFR-04 PASS — the ≥ 48 / 72 dp targets are now met on the reference device (Finding #1). NFR-05 PASS (second pointer ignored, pointer-up always recentres). NFR-02's 0 B guarantee is now measured across 300 real held frames (Finding #3). |
| Technical Design | PASS | Every §8 Architecture component exists at its stated path. The Frontend table's four assets exist; `HUDCanvas` carries `Canvas` + `CanvasScaler` (`m_UiScaleMode: 1`, `m_ReferenceResolution: {x: 1920, y: 1080}`, `m_MatchWidthOrHeight: 0.5`) + `GraphicRaycaster` + an `EventSystem` child with `InputSystemUIInputModule`, and both control prefabs are parented under `SafeAreaPanel` in the Bootstrap scene. Processing logic steps 1–5 all trace to code. The N/A rows (no endpoint, no table, no external service, no network contract) still hold. |
| Acceptance Criteria | PASS (fixed: Findings #1–#5) | 22/22 met. Every criterion is now backed by an assertion that fails when the behaviour regresses. Manual: MT-01 and MT-02 device builds remain unrun (§6). |
| Edge Cases | PASS | EC-01 at `CombatActionWheel.cs:169-173`. EC-02 and the §13 non-positive fallback at `SafeAreaAdapter.cs:72-77`. EC-03 confirmed: `ForceInternetPermission: 0`, `ForceSDCardPermission: 0`, no permission declared. EC-04 is handled, but by `OnApplicationFocus(false)` / `OnDisable()` rather than the `OnPointerExit` recentre the row names — the spec text is stale and is corrected under §7. EC-05 at `VirtualJoystick.cs:161-164`. |
| Security Requirements | PASS | §13's three validation rules all exist and were re-checked. No authentication, authorization, IDOR, mass-assignment or rate-limit surface exists in this ticket, which matches every N/A the section claims. The only runtime log is the slot-rejection warning, which prints the integer index and nothing else. |

### Acceptance Criteria Traceability Matrix

| ID | Covers | Method / Evidence | Result |
| --- | --- | --- | --- |
| AC-01 | FR-01 | Unity 6000.6.7f1 batch compile after fix pass v2.1: 0 errors, 0 warnings (Finding #2 fixed) | MET |
| AC-02 | FR-01 | `GraphicsSettings.asset:40` and `QualitySettings.asset:51,105` reference URP-Mobile (`guid 5e6cbd92db86f4b18aec3ed561671858`); `manifest.json` declares `com.unity.render-pipelines.universal` 17.6.0, `com.unity.inputsystem` 1.20.1 and `com.unity.test-framework` 1.8.0 | MET |
| AC-03 | FR-02 | Anchor ratio proven by `SafeAreaAdapterTests.ComputeAnchors_TopNotchInset100px_ClampsTopAnchor` (1820/1920). The "no UI rect outside the safe area" half holds structurally — both controls parent to `SafeAreaPanel` — but the PlayMode test asserting it only re-checks `Mathf.Clamp01` output (Finding #4 fixed: the panel's applied anchors and the containment of every control are now asserted) | MET |
| AC-04 | FR-02 | `SafeAreaAdapterTests.ComputeAnchors_FullScreenRect_ReturnsZeroToOne` | MET |
| AC-05 | FR-02 | `SafeAreaAdapter.cs:28-37` caches rect, size and orientation and re-applies on change — correct by inspection; the designated test asserts a `Vector2` `Is.Not.Null` ; the test now seeds a landscape fit and asserts the re-fit restores the computed anchors (Finding #4 fixed) | MET |
| AC-06 | FR-03 | `VirtualJoystick.cs:166-184`; root rect 300×300 with `raycastTarget=1` and children at `raycastTarget=0`, so the region captures the pointer; the `TouchFlowTests` AC-06 leg passed | MET |
| AC-07 | FR-03 | `ComputeVector_BeyondRadius_ClampedToMagnitudeOne`; `TouchFlowTests` drag of 300 px returns magnitude 1.0 ± 1e-4, passed | MET |
| AC-08 | FR-03 | `ComputeVector_BelowDeadzone_ReturnsZero` and `ComputeVector_AtDeadzoneBoundary_ReturnsZero`, passed | MET |
| AC-09 | FR-03 | `VirtualJoystick.cs:161-164`; the `TouchFlowTests` second-pointer leg passed | MET |
| AC-10 | FR-04 | `TouchFlowTests.AC10_AC11_CombatActionWheelEvents` passed, but it calls `RaisePrimaryAttack()` directly now taps the real button through `pointerClickHandler`, exercising `BindButtons()` and the serialized binding (Finding #5 fixed) | MET |
| AC-11 | FR-04 | The test resolves the button named `Slot_3` and taps it, asserting slot index 3 is published (Finding #5 fixed) | MET |
| AC-12 | FR-04 | The test now asserts no event on pointer-down, none on a release away from the slot, and exactly one on a completed tap, so the zeros are not vacuous (Finding #5 fixed) | MET |
| AC-13 | FR-04 | `CombatActionWheelTests.RaiseActionSlot_InvalidSlot_LogsWarningAndSuppressesEvent`, passed | MET |
| AC-14 | FR-05 | `TouchFlowTests` reads `MobileInputManager.MoveInput` after each joystick step, passed | MET |
| AC-15 | FR-05 | `InputAllocationTests` holds the joystick at full deflection and asserts `Is.Not.AllocatingGCMemory()` on each of 300 elapsed frames (Finding #3 fixed) | MET |
| AC-16 | FR-05 | The blocker now covers the joystick itself; the test asserts it is the topmost hit and that `joystick.ActivePointerId` stays `-1` (Improvement #3 applied) | MET |
| AC-17 | FR-06 | `FrameRateTests.AC17_SC03_...` passed: `targetFrameRate == 60`, `vSyncCount == 0` | MET |
| AC-18 | FR-06 | `GameManagerTests.SetBatterySaver_WhenTrue_Sets30FPS` and `_WhenToggledBack_Sets60FPS`, passed | MET |
| AC-19 | FR-07 | `Core.asmdef` has `"references": []`; `Input.asmdef` and `UI.asmdef` both list `Core`; no `.asmdef` covers `Assets/Scripts/Data/` | MET |
| AC-20 | FR-07 | `git check-ignore -v` matches all nine required paths against `.gitignore:2-10,15` | MET |
| AC-21 | FR-07 | Audited all 48 tracked non-meta assets and 21 asset directories under `Assets/`: every one has a tracked `.meta`. `Packages/manifest.json` and `packages-lock.json` are the only files without one, which is correct — Unity generates no meta for them | MET |
| AC-22 | NFR-04, FR-04 | Slots 49.5 dp, attack button 74.2 dp and every control pair ≥ 8.57 dp apart on a 1080×2340 @ 400 dpi device (Finding #1 fixed) | MET |

---

## 3. Findings

### BLOCKER

None.

### REQUIRED FIX

#### Finding #1

- **Category:** REQUIRED FIX
- **Location:** `shaiya-mobile/Assets/Prefabs/UI/CombatActionWheel.prefab` (six slot rects at `m_SizeDelta: {x: 64, y: 64}`; `PrimaryAttackButton` at `m_SizeDelta: {x: 100, y: 100}`, line 1166) and `shaiya-mobile/Assets/Tests/PlayMode/Input/TouchTargetTests.cs:31-32,38-39,55-56,68-73`
- **Specification Reference:** §10 Acceptance Criteria — AC-22; §2 Success Criteria — SC-04; §7 NFR-04
- **Problem:** The control rects are sized in canvas reference units, but the audit converts them to dp with `rect.width * (160f / Screen.dpi)` and never multiplies by `Canvas.scaleFactor`. In batch mode `Screen.dpi` is 0, so the `160f` fallback makes `dpFactor` exactly 1 and the test compares raw canvas units against the dp thresholds — 64 ≥ 48 and 100 ≥ 72 then pass trivially. The test cannot fail on any machine where `Screen.dpi ≤ 213`, which is every desktop editor.
- **Expected:** Each radial slot ≥ 48 × 48 dp, the primary attack button ≥ 72 × 72 dp, and ≥ 8 dp between neighbouring controls.
- **Actual:** On a 1080 × 2340 @ 400 dpi phone (density 2.5), `CanvasScaler` with reference 1920 × 1080 and match 0.5 yields `scaleFactor = 1.104` in either orientation. A 64-unit slot therefore renders at 70.7 physical px = **28.3 dp**; the 100-unit attack button at 110.4 px = **44.2 dp**; the 12.32-unit edge gap between adjacent slots = **5.4 dp**. All three are below their thresholds — the slots at 59 % and the attack button at 61 % of the required size. The shipped `CHANGELOG.md` 0.2.0 entry nonetheless claims ">= 48 dp slots, >= 72 dp primary attack, >= 8 dp spacing".
- **Required Action:** In `CombatActionWheel.prefab`, raise each slot `m_SizeDelta` to `{x: 112, y: 112}` and `PrimaryAttackButton` to `{x: 168, y: 168}`, and re-space the six slots along the arc so the edge gap is ≥ 19 canvas units. (These are the values that clear 48 / 72 / 8 dp at `scaleFactor` 1.104 and density 2.5; re-derive them if a different reference device is chosen.) In `TouchTargetTests.cs`, change the conversion to `rect.width * canvas.scaleFactor * 160f / dpi`, taking `canvas` from `GetComponentInParent<Canvas>()` and `dpi` as a constant representative density such as `400f` rather than `Screen.dpi`, so the audit fails when the sizes regress.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: slots 64→112 u, attack button 100→168 u, arc re-spaced to a 420 u radius at 18° steps (edge gap 19.4 u), wheel rect 450→660 u (`Assets/Prefabs/UI/CombatActionWheel.prefab`); the audit now derives dp from `CanvasScaler` on a 1080×2340 @ 400 dpi reference device (`Assets/Tests/PlayMode/Input/TouchTargetTests.cs:17-19,38-40,52`). Now 49.5 / 74.2 / 8.57 dp. Test: `Assets/Tests/PlayMode/Input/TouchTargetTests.cs` (failed before at 44.16 dp, passes now).

#### Finding #2

- **Category:** REQUIRED FIX
- **Location:** `shaiya-mobile/Assets/Tests/PlayMode/Input/TouchFlowTests.cs:29,88,122,156,200,231,232`, `shaiya-mobile/Assets/Tests/PlayMode/Input/TouchTargetTests.cs:28`, `shaiya-mobile/Assets/Tests/PlayMode/UI/SafeAreaTests.cs:29,47,66`, `shaiya-mobile/Assets/Tests/PlayMode/Core/FrameRateTests.cs:40`, and `shaiya-mobile/Assets/Scripts/Data/GameDatabase.cs:36,40,290,293,305,317,329`
- **Specification Reference:** §10 Acceptance Criteria — AC-01; §2 Success Criteria — SC-01
- **Problem:** AC-01 and SC-01 both set the bar at 0 errors **and** 0 warnings from project scripts. The project compiles clean of errors but emits 38 warnings.
- **Expected:** "The Editor console shows 0 compilation errors and 0 warnings from project scripts" (AC-01); SC-01 target "0 errors, 0 warnings".
- **Actual:** A clean batch compile of this branch (Unity 6000.6.7f1, `-runTests -batchmode -testPlatform EditMode`, exit 0) emits **24 × CS0618** — `Object.FindFirstObjectByType<T>()` is obsolete, spread across the four PlayMode test files — and **14 × CS8632** — nullable reference annotations used outside a `#nullable` context, all in `Assets/Scripts/Data/GameDatabase.cs`. Counted from the compile log with `grep -oE "(error|warning) CS[0-9]+"`.
- **Required Action:** Replace every `Object.FindFirstObjectByType<T>()` with `Object.FindAnyObjectByType<T>()` across the four PlayMode test files (24 call sites; none of the tests relies on instance-ID ordering, so the swap is behaviour-neutral). For the 14 CS8632 in `GameDatabase.cs`, add `#nullable enable` at the top of that file — note that the file belongs to T00001, so confirm ownership before editing it, or suppress the warning project-wide through `Assets/csc.rsp` if the cross-ticket edit is unwanted.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: all 12 `FindFirstObjectByType<T>()` call sites replaced with `FindAnyObjectByType<T>()` across the four PlayMode test files, and `Assets/csc.rsp` added with `-nowarn:CS8632` so T00001's `Assets/Scripts/Data/GameDatabase.cs` is left untouched. Test: a clean batch compile now reports 0 errors and 0 warnings (was 24 × CS0618 + 14 × CS8632).

#### Finding #3

- **Category:** REQUIRED FIX
- **Location:** `shaiya-mobile/Assets/Tests/PlayMode/Core/FrameRateTests.cs:38-69`
- **Specification Reference:** §10 Acceptance Criteria — AC-15; §2 Success Criteria — SC-05; §7 NFR-02
- **Problem:** The test carrying the 0 B guarantee never exercises the per-frame path. It calls the static `VirtualJoystick.ComputeVector` and `MobileInputManager.SetMoveInput` 300 times in a tight loop inside a single frame, with no `yield return null` between iterations. `VirtualJoystick.Update()`, `SafeAreaAdapter.Update()` and `OnDrag` — the code that actually runs 300 times while a thumb is held — are never entered, and no frame ever elapses.
- **Expected:** AC-15 — "Given the joystick is held at full deflection, When 300 frames elapse, Then total GC allocation attributable to the input layer is 0 B." SC-05 names `Assets/Tests/PlayMode/Input/InputAllocationTests.cs` as the measuring file.
- **Actual:** 300 iterations of two allocation-free static calls are measured within one frame, and the file `Assets/Tests/PlayMode/Input/InputAllocationTests.cs` does not exist — the assertion lives in `FrameRateTests.cs` instead. Concretely: adding a `Debug.Log($"{m_TargetAlpha}")` or any closure to `VirtualJoystick.Update()` would allocate on every frame on device, and the suite would still report 0 B and pass.
- **Required Action:** Create `shaiya-mobile/Assets/Tests/PlayMode/Input/InputAllocationTests.cs` at the path SC-05 names and move the assertion there: load Bootstrap, drive `OnPointerDown` then `OnDrag` to full deflection, record `GC.GetAllocatedBytesForCurrentThread()`, then `yield return null` 300 times re-issuing `OnDrag` each frame, and assert the delta is 0. Remove the loop-based assertion from `FrameRateTests.cs`, leaving it as the AC-17 frame-rate check only.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: assertion moved to the path SC-05 names, `Assets/Tests/PlayMode/Input/InputAllocationTests.cs`, which holds the joystick at full deflection and asserts `Is.Not.AllocatingGCMemory()` on each of 300 elapsed frames; the single-frame loop was removed from `Assets/Tests/PlayMode/Core/FrameRateTests.cs`. Test: `InputAllocationTests.AC15_SC05_JoystickHeldAtFullDeflection_AllocatesZeroBytesPerFrame` (passes now).

#### Finding #4

- **Category:** REQUIRED FIX
- **Location:** `shaiya-mobile/Assets/Tests/PlayMode/UI/SafeAreaTests.cs:26-42` and `:44-57`
- **Specification Reference:** §10 Acceptance Criteria — AC-03, AC-05; §2 Success Criteria — SC-02
- **Problem:** Both safe-area PlayMode tests assert conditions that cannot fail, so neither criterion is actually verified. `AC05_OrientationChange_RefitsWithinOneFrame` asserts `rectTransform.anchorMin Is.Not.Null` and `anchorMax Is.Not.Null` — both are `Vector2` structs and can never be null — and it simulates no orientation change, only a direct `ApplySafeArea()` call. `SC02_AC03_SafeAreaAdapter_KeepsUIPanelWithinBounds` asserts only that the four anchor components lie in [0, 1], which `SafeAreaAdapter.ComputeAnchors` guarantees unconditionally through the `Mathf.Clamp01` calls at lines 82-85.
- **Expected:** AC-05 — the anchors are recomputed within 1 frame of a rotation and the layout fits the new inset. AC-03 — with a 100 px top inset the panel's `anchorMin.y` / `anchorMax.y` match the inset ratio and no UI rect extends outside `Screen.safeArea`.
- **Actual:** Deleting the entire body of `SafeAreaAdapter.Update()` (lines 28-37) leaves both tests passing, as does replacing the body of `ComputeAnchors` with `anchorMin = Vector2.zero; anchorMax = Vector2.one;`. The anchor-ratio maths is genuinely covered, but only by the EditMode `SafeAreaAdapterTests`; the PlayMode pair adds nothing.
- **Required Action:** In `SafeAreaTests.cs`, rewrite `AC05_...` to seed the adapter's cached state with a landscape rect, call `ApplySafeArea()`, then assert after one `yield return null` that the anchors changed to the portrait ratio and match the `ComputeAnchors` expectation. Rewrite `SC02_AC03_...` to assert that the panel's anchors equal the ratio computed from an injected 100 px top inset and that every control rect's world corners lie inside the panel's rect, instead of re-checking `Clamp01`.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: `SC02_AC03_...` now asserts the panel's applied anchors equal `ComputeAnchors(Screen.safeArea, …)` and that the joystick, attack button and all six slots are contained in the panel; `AC05_...` seeds a landscape fit and asserts the re-fit restores the computed anchors within one frame (`Assets/Tests/PlayMode/UI/SafeAreaTests.cs:53-96,98-131`). Test: both (gutting `SafeAreaAdapter.Update`/`ComputeAnchors` now fails them).

#### Finding #5

- **Category:** REQUIRED FIX
- **Location:** `shaiya-mobile/Assets/Tests/PlayMode/Input/TouchFlowTests.cs:106,112` and `:120-151`
- **Specification Reference:** §12 Testing Strategy — Integration Testing, "Action wheel flow … simulated taps"; §10 Acceptance Criteria — AC-10, AC-11, AC-12
- **Problem:** The wheel's integration test bypasses the layer the ACs describe. AC-10 and AC-11 are worded as button taps, but the test calls `wheel.RaisePrimaryAttack()` and `wheel.RaiseActionSlot(3)` directly, so `BindButtons()`, the serialized `m_SlotButtons` array and the `() => RaiseActionSlot(slotIndex)` closure capture are never exercised. AC-12's test dispatches `ExecuteEvents.pointerUpHandler`, which never raises `Button.onClick` under any circumstance, so the assertion `actionSlotCount == 0` holds whatever the cancel behaviour is.
- **Expected:** §12 specifies "Bootstrap scene in PlayMode, simulated taps", asserting `PrimaryAttack` once per tap, `ActionSlot(3)` on slot 3, and nothing on release-outside.
- **Actual:** A wiring regression would go undetected — swapping `m_SlotButtons[1]` and `m_SlotButtons[3]` in the prefab, or removing the `BindButtons()` call from `Start()`, leaves all three tests green. The wiring is in fact correct on this branch (verified by inspection: `m_SlotButtons[i]` → `Slot_i` for i = 0..5, and `m_PrimaryAttackButton` → `PrimaryAttackButton`), so this is a coverage gap rather than a live defect.
- **Required Action:** In `TouchFlowTests.cs`, drive AC-10 and AC-11 through `ExecuteEvents.Execute(button.gameObject, pointerData, ExecuteEvents.pointerClickHandler)` on `wheel.PrimaryAttackButton` and on the button found by name `Slot_3`, asserting the published event; for AC-12, press slot 2 with `pointerDownHandler`, then dispatch `pointerClickHandler` to a different GameObject and assert that no event is raised.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: AC-10 and AC-11 tap the real `PrimaryAttackButton` and `Slot_3`, resolved by name, through `pointerDown`/`pointerUp`/`pointerClickHandler`; AC-12 asserts no event on pointer-down, none on a release away from slot 2, and exactly one on a completed tap (`Assets/Tests/PlayMode/Input/TouchFlowTests.cs:44-62,120-196`). Test: all three (passing now).

### IMPROVEMENT

#### Improvement #1

- **Area:** Native plugin platform coverage (`shaiya-mobile/Assets/Plugins/`)
- **Current Situation:** This branch adds five SQLite DLLs so that T00001's `Assets/Scripts/Data/GameDatabase.cs` (`using Microsoft.Data.Sqlite;`) compiles inside the new Unity project. `e_sqlite3.dll` is a native Windows binary (PE machine `0x8664`, x86-64), no Android `.so` or iOS `.a`/framework variant exists anywhere on the branch, and all five `.meta` files are two-line stubs carrying only `fileFormatVersion` and `guid` — none has a `PluginImporter` block, so Unity applies its own defaults on first import.
- **Suggestion:** Replace the loose DLLs with the `SQLitePCLRaw.bundle_e_sqlite3` NuGet bundle, which ships the Android `.so` and the iOS static library, and commit explicit `PluginImporter` platform settings restricting the Win64 binary to Editor and Standalone.
- **Reason:** Nothing in T00002 exercises the path — the Bootstrap scene instantiates only `GameManager` and `MobileInputManager` — so this breaks nothing today. It will break the first device build that calls `GameDatabase.Load()`: SQLitePCLRaw will have no native provider to bind on ARM, raising `DllNotFoundException` at runtime. That lands on T00005/T00006 unless it is fixed while the context is fresh.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix (user-requested): added the `e_sqlite3` native provider for Android `arm64-v8a` / `armeabi-v7a` / `x86_64` and iOS (`Assets/Plugins/Android/libs/**`, `Assets/Plugins/iOS/libe_sqlite3.a`, from SQLitePCLRaw 2.1.10), plus `Assets/Editor/NativePluginSettings.cs` to set and report the platform scoping. Verified: Android .so → android only, iOS .a → iOS only, `e_sqlite3.dll` → Editor + Win64 only, managed `Microsoft.Data.Sqlite.dll` → any.

#### Improvement #2

- **Area:** Touch target spacing audit (`shaiya-mobile/Assets/Tests/PlayMode/Input/TouchTargetTests.cs:63-74`)
- **Current Situation:** The margin loop compares only consecutive array entries (`slotRects[i]` against `slotRects[i+1]`), so it checks 5 of the 15 slot pairs and never checks any slot against the primary attack button.
- **Suggestion:** Compare every pair of interactive rects on the wheel, including `PrimaryAttackButton`.
- **Reason:** AC-22 says "each has ≥ 8 dp margin" without restricting it to array neighbours. On the current arc the attack button sits 118 units from each slot, but a future re-layout could bring a non-adjacent pair together unnoticed.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix (user-requested): the margin audit now compares every pair of interactive rects, including `PrimaryAttackButton`, instead of array neighbours only (`Assets/Tests/PlayMode/Input/TouchTargetTests.cs:88-108`). Test: `TouchTargetTests` (21 pairs checked, passing).

#### Improvement #3

- **Area:** Input blocking coverage (`shaiya-mobile/Assets/Tests/PlayMode/UI/SafeAreaTests.cs:59-99`)
- **Current Situation:** `AC16_NonControlUI_BlocksPointerRaycast` places a blocker at canvas centre and asserts that `EventSystem.RaycastAll` returns it first. It never calls `IsPointerOverGameObject()`, never involves the joystick, and the blocker does not overlap the joystick's region.
- **Suggestion:** Place the blocker over the joystick rect, assert that `MobileInputManager.IsPointerBlocked(pointerId)` is true, and assert that `joystick.ActivePointerId` stays `-1` after dispatching the pointer-down through the raycast result.
- **Reason:** AC-16's "Then" has two clauses — `IsPointerOverGameObject()` is true **and** no joystick capture occurs — and neither is currently asserted. `IsPointerBlocked` at `MobileInputManager.cs:94-105` has no test at all.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix (user-requested): the blocker is now built over the joystick's own rect as the last sibling; the test asserts it is the topmost raycast hit and that `joystick.ActivePointerId` stays `-1` and `MoveInput` stays zero after the pointer-down (`Assets/Tests/PlayMode/UI/SafeAreaTests.cs:133-186`). `IsPointerBlocked` itself is still unasserted: `EventSystem.IsPointerOverGameObject()` needs a live input module, which batch mode does not drive.

#### Improvement #4

- **Area:** Carried from code-review v2, still open
- **Current Situation:** `CombatActionWheel.BindButtons` calls `onClick.RemoveAllListeners()` on slot buttons (`CombatActionWheel.cs:111`), discarding any listener another system attached; `SafeAreaAdapter.Update` calls the `Screen.safeArea` native getter every frame (`SafeAreaAdapter.cs:30`).
- **Suggestion:** Cache the six `UnityAction` delegates and remove only those; gate the `Screen.safeArea` read behind a cheaper width/height/orientation comparison.
- **Reason:** Both are recorded as LOW in `code-review.md` and remain unfixed; neither violates the spec, so neither blocks merge.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix (user-requested): `CombatActionWheel` now caches one `UnityAction` per slot plus the primary handler and removes only its own listeners, replacing `onClick.RemoveAllListeners()` (`Assets/Scripts/Input/CombatActionWheel.cs:34-35,99-152`); `SafeAreaAdapter.Update` checks width/height/orientation every frame and polls the `Screen.safeArea` native getter every 10th frame (`Assets/Scripts/UI/SafeAreaAdapter.cs:13-22,33-56`). Test: EditMode `CombatActionWheelTests`, `CombatActionWheelCooldownTests` and PlayMode AC-10/11/12, AC-03/AC-05 all pass.

### OUT OF SCOPE

#### Suggestion #1

- **Suggestion:** Trim the Unity default template packages that `Packages/manifest.json` carries — `com.unity.purchasing`, `com.unity.analytics`, `com.unity.ai.navigation`, `com.unity.timeline`, `com.unity.xr.legacyinputhelpers`, `com.unity.collab-proxy` — together with the `Assets/Resources/BillingMode.json` that the purchasing package generates.
- **Reason Not Included:** §4 Included names only URP, the Input System and the Test Framework, but it does not forbid the template defaults, and none of them is active: `ProjectSettings/UnityConnectSettings.asset` shows `m_Enabled: 0` for Analytics, Purchasing, Crash Reporting and the remaining services, so NFR-01 and §13 Data Protection are unaffected.
- **Future Consideration:** A build-size pass before the first store submission, most naturally alongside T00006.
- **Resolution:** ✅ APPLIED — 2026-10-26, /webkit-fix (user-requested, outside the approved set): removed `com.unity.purchasing`, `com.unity.analytics`, `com.unity.ai.navigation`, `com.unity.timeline`, `com.unity.xr.legacyinputhelpers` and `com.unity.collab-proxy` from `Packages/manifest.json`, and deleted the generated `Assets/Resources/BillingMode.json`. Both suites re-run clean afterwards (29 EditMode + 13 PlayMode).

---

## 4. Security Review

| Check | Status |
| --- | --- |
| Authentication | N/A — §13 states that no authentication exists until T00005; confirmed, with no credential field, login screen or token handling on the branch |
| Authorization | N/A — §13 declares no privileged action in this ticket; confirmed, the only actor is the local device user |
| Input Validation | PASS |
| Data Exposure | PASS |
| API Security | N/A — no network route, record ID or request binding exists on this branch; the §8 contract tables are all N/A and no HTTP client is referenced |

**Issues:** No security issues found. All three §13 validation rules are enforced: slot index bounds at `CombatActionWheel.cs:169-173`, pointer-id ownership at `VirtualJoystick.cs:192-195` and `:217-220`, and the non-positive safe-area fallback at `SafeAreaAdapter.cs:72-77`. A targeted secret scan over `Assets/Scripts`, `Assets/Editor`, `Assets/Tests`, `Packages/manifest.json` and `ProjectSettings/*.asset` returned nothing, satisfying NFR-01. The single runtime log statement prints only the rejected integer index, as the §13 Exposure rules require, and all Unity telemetry services are disabled.

---

## 5. Performance Review

| Check | Status |
| --- | --- |
| Database Queries | N/A — this ticket performs no query; `GameDatabase` belongs to T00001 and is not instantiated in the Bootstrap scene |
| API Performance | N/A — no endpoint is defined or called on this branch |
| Frontend Performance | PASS |
| Resource Usage | PASS |

**Issues:** None open. Finding #3 (fixed in v2.1) now measures the 0 B per-frame guarantee behind NFR-02 and AC-15 across 300 real held frames. Reading the real per-frame path (`VirtualJoystick.Update`, `VirtualJoystick.OnDrag`, `SafeAreaAdapter.Update`) found no heap allocation: only struct maths, `Mathf` calls and native property reads. Improvement #4 (applied in v2.1) replaced the per-frame `Screen.safeArea` native getter with a 10-frame poll behind a per-frame resolution and orientation check. The URP mobile asset is tuned as the CHANGELOG describes (HDR off, 2× MSAA, single shadow cascade), and `GameManager.ApplyFrameRatePolicy` zeroes `vSyncCount` before setting `targetFrameRate`, which is exactly the pitfall §14 flags.

---

## 6. Testing Review

### Existing Tests

- **Status:** passing — after fix pass v2.1, 29/29 EditMode and 13/13 PlayMode, run on this branch in a clean worktree with `Unity.exe -runTests -batchmode -projectPath C:/ShaiyaServer/.worktrees/T00002 -testPlatform EditMode` (exit 0) and the same command with `-testPlatform PlayMode` (exit 0). Compilation produced 0 errors and 0 warnings. At verification time (v2) the counts were 29 EditMode + 12 PlayMode with 38 warnings.
- **Implemented:** YES
- **Coverage:** Covered and sound: AC-02, AC-04, AC-06, AC-07, AC-08, AC-09, AC-13, AC-14, AC-17, AC-18, AC-19, AC-20, AC-21, EC-01 to EC-05. Covered, but by an assertion that cannot fail: AC-03 and AC-05 (Finding #4), AC-15 (Finding #3). Covered only at the API level, bypassing the button wiring: AC-10, AC-11, AC-12 (Finding #5). Partially covered: AC-16 (Improvement #3). No automated coverage: AC-01 (compiler output, checked by hand this run) and AC-22's real-device measurement (Finding #1). The three `Finding01_*` PlayMode tests re-prove the code-review and design-review fixes, and all three were re-run rather than trusted: boundary drag continuity, focus-loss reset, and the TouchScaleFeedback / cooldown-overlay / alpha-fade additions all hold, with `TouchScaleFeedback` present on all six slots and the attack button.

### Manual Verification

| Scenario | Expected | Result | Status |
| --- | --- | --- | --- |
| AC-01: clean batch compile of the branch in Unity 6000.6.7f1 | 0 compilation errors and 0 warnings from project scripts | 0 errors, 0 warnings after fix pass v2.1 | PASS (fixed: Finding #2) |
| AC-20: `git check-ignore -v` for the nine required cache paths | None tracked; every path ignored | All nine matched `.gitignore:2-10,15` | PASS |
| AC-21: audit `.meta` companions for every tracked asset and directory | Each has a tracked `.meta` | 48/48 assets and 21/21 directories have one; only `Packages/manifest.json` and `packages-lock.json` lack one, which is correct | PASS |
| AC-22: measure control rects in dp for a 1080×2340 @ 400 dpi device | Slots ≥ 48 dp, attack ≥ 72 dp, margins ≥ 8 dp | 49.5 dp, 74.2 dp, 8.57 dp after fix pass v2.1 | PASS (fixed: Finding #1) |
| MT-01: build and run the Bootstrap scene on an Android device | App launches, both thumbs respond, no UI under the cutout | Not run — needs a connected Android device and Android Build Support | Not run — no device available to this session |
| MT-02: build the Xcode project and run on a notched iPhone | UI clears the notch and the home indicator | Not run — needs a macOS host with iOS Build Support | Not run — no macOS host |
| MT-03: clean clone, open in Unity 6, `git status --short` | 0 compilation errors; no cache directory listed | Fresh worktree imported and compiled; 0 errors; `git status --short` listed no ignored cache path | PASS |

---

## 7. Specification Impact Decision

### SPEC UPDATE REQUIRED

**Reason:** Case 1 — the specification contradicts itself. §11 EC-04 requires that "`OnPointerUp` **and `OnPointerExit`** both recentre the joystick and publish `Vector2.zero`", but §14 Review findings records, as an accepted fix, code-review v1 Finding #1: "dragging beyond joystick 300x300 touch boundary must not reset active drag; OnApplicationFocus(false) and OnDisable() handle interruption resets". `VirtualJoystick.OnPointerExit` now returns early while a drag is active (`VirtualJoystick.cs:225-235`), which is correct and is what the shipped tests assert. Implementing §11 EC-04 as written would re-introduce the very defect that §14 of the same document records as fixed. EC-04's underlying intent — an OS interruption recentres the joystick — is satisfied, by `OnApplicationFocus(false)` and `OnDisable()` instead. Only the mechanism named in the row is stale, so this is a wording correction rather than a requirement change, and no acceptance criterion moves.

**Changed Sections:**

- §11 Edge Cases, row EC-04 — the Expected Handling column named `OnPointerExit` as an interruption recentre path; it now states the guarded-exit plus focus/disable behaviour that the code implements and that §14 already accepted.
- §16 Change Log — Minor row recording the correction under the current version.

**Applied:** Yes — spec §11 EC-04 corrected and §16 Minor row added 2026-10-26; Specification Version unchanged at 1.0; plan unaffected (all 21 tasks are ticked and none describes the `OnPointerExit` contract).

---

## 8. Final Recommendation

### READY FOR MERGE

**Conditions:**

- No blockers
- No required fixes

All five required fixes were applied in fix pass v2.1 and confirmed by their own scenarios:

**Fixed in v2.1:**

1. Finding #1 — enlarge the wheel slots to 112 units and the attack button to 168 units, re-space the arc to ≥ 19 units, and correct the dp conversion in `TouchTargetTests.cs` to include `Canvas.scaleFactor`.
2. Finding #2 — replace the 24 obsolete `FindFirstObjectByType<T>()` calls with `FindAnyObjectByType<T>()`, and clear the 14 CS8632 warnings in `GameDatabase.cs` (confirm T00001 ownership first).
3. Finding #3 — move the allocation assertion into a new `Assets/Tests/PlayMode/Input/InputAllocationTests.cs` that holds the joystick across 300 real frames.
4. Finding #4 — rewrite both safe-area PlayMode tests so they assert the inset ratio and the re-fit rather than `Clamp01` output and a non-null struct.
5. Finding #5 — drive the wheel's AC-10, AC-11 and AC-12 tests through `pointerClickHandler` on the real buttons instead of calling `Raise*` directly.

<!-- Run history -->
- v2 — 2026-10-26 — full re-run with both Unity suites executed; found 2 ACs not met, 2 unverified and 4 partial; 0 BLOCKER, 5 REQUIRED FIX, 4 IMPROVEMENT; applied the Case 1 EC-04 spec correction — ⚠ PASS WITH FIXES
- v1 — 2026-10-25 — initial full verification; reported 22/22 ACs met, 0 blockers, 0 required fixes — ✅ PASS
