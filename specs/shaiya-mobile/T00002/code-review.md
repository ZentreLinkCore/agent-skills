# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00002 (shaiya-mobile) |
| Branch | `T00002` (base `origin/main`; this run reviews the uncommitted fix-pass delta: 12 modified files, +361/-241 lines, plus 7 new files) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-10-26 |
| Review Run | v3.1 — fix pass 2026-10-26 by /webkit-fix: Findings #1–#6 fixed; not re-reviewed |

---

## Summary

### Overall Code Quality

APPROVED (after fix pass v3.1)

### Summary

Fix pass v3.1 (2026-10-26): Findings #1–#6 fixed by /webkit-fix and confirmed by their own scenarios, except #1 and #6, which are device-build behaviours closed by tracing. The fix pass is sound: the two production changes are correct, the rewritten tests now fail when the behaviour they guard regresses, and both suites pass with zero compiler diagnostics. The most consequential problem was that the newly added Android/iOS SQLite natives shipped without a `link.xml`, so IL2CPP managed stripping could remove the very provider registration the change exists to enable; that is now closed, along with the portrait control clearance and the four smaller findings.

---

## Changed Areas

- **Frontend:** `Assets/Prefabs/UI/CombatActionWheel.prefab` — six slots 64→112 u, primary attack 100→168 u, arc re-spaced to a 420 u radius at 18° steps, root rect 450→660 u.
- **Backend:** `Assets/Scripts/Input/CombatActionWheel.cs` — cached `UnityAction` handlers replace `onClick.RemoveAllListeners()`; `Assets/Scripts/UI/SafeAreaAdapter.cs` — `Screen.safeArea` now polled every 10th frame behind a per-frame resolution and orientation check.
- **Database:** None. `Assets/Plugins/Android/libs/**` and `Assets/Plugins/iOS/libe_sqlite3.a` add the native SQLite provider used by T00001's data bridge, but no schema, query or table changes.
- **Other:** `Assets/Tests/PlayMode/**` — `InputAllocationTests.cs` added; `FrameRateTests.cs`, `TouchFlowTests.cs`, `TouchTargetTests.cs`, `SafeAreaTests.cs` rewritten. `Assets/csc.rsp` added. `Assets/Editor/NativePluginSettings.cs` added. `Packages/manifest.json` and `packages-lock.json` drop six template packages; `Assets/Resources/BillingMode.json` deleted. `CHANGELOG.md` updated by the versioning phase.

---

## Findings

### CRITICAL

None.

### HIGH

None.

### MEDIUM

#### Finding #1

- **Finding:** Build correctness — native SQLite providers added without a `link.xml`, so IL2CPP stripping can remove the managed provider registration
- **File:** [`Assets/Plugins/iOS/libe_sqlite3.a`](Assets/Plugins/iOS/libe_sqlite3.a)
- **Line:** n/a — missing `Assets/link.xml`
- **Issue:** The change adds the native `e_sqlite3` binaries for Android and iOS so that `Assets/Scripts/Data/GameDatabase.cs` can open a connection in a device build. The managed half of that path — `SQLitePCLRaw.provider.e_sqlite3` and `SQLitePCLRaw.batteries_v2` — is reached only through provider registration, not through a direct static call chain that the IL2CPP linker can follow. `ProjectSettings/ProjectSettings.asset:189` has `stripEngineCode: 1` and `managedStrippingLevel: {}` (the IL2CPP default, `Low`), and no `link.xml` exists anywhere under `Assets/`. On an IL2CPP Android or iOS build the provider types can be stripped, and `SqliteConnection.Open()` then throws at runtime with no compile-time or test-time signal.
- **Why It Matters:** This is the single scenario the plugin addition exists to enable, and the failure is silent here: nothing in T00002 calls `GameDatabase`, no test covers it, and the editor (Mono, unstripped) will never reproduce it. It surfaces for the first time on a device build in T00005 or T00006, far from the change that caused it.
- **Recommended Fix:** Add `Assets/link.xml` preserving the managed SQLite assemblies, and commit it with a `.meta`:
  `<linker><assembly fullname="SQLitePCLRaw.core" preserve="all"/><assembly fullname="SQLitePCLRaw.provider.e_sqlite3" preserve="all"/><assembly fullname="SQLitePCLRaw.batteries_v2" preserve="all"/><assembly fullname="Microsoft.Data.Sqlite" preserve="all"/></linker>`
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: added `Assets/link.xml` preserving `Microsoft.Data.Sqlite`, `SQLitePCLRaw.core`, `SQLitePCLRaw.batteries_v2` and `SQLitePCLRaw.provider.e_sqlite3` from IL2CPP managed stripping, committed with its `.meta`. Test: none — the failure is an IL2CPP device-build behaviour that cannot be reproduced in the editor or in batch mode. Traced: `GameDatabase.cs:61` → `SqliteConnection.Open()` → SQLitePCLRaw provider registration → the four assemblies now named in `link.xml`.

#### Finding #2

- **Finding:** Usability — enlarging the wheel cut the portrait gap between the joystick and the wheel from ~122 dp to ~12 dp
- **File:** [`Assets/Prefabs/UI/CombatActionWheel.prefab`](Assets/Prefabs/UI/CombatActionWheel.prefab#L1099)
- **Line:** 1099 (root `m_SizeDelta` 660×660) and the six slot `m_AnchoredPosition` entries
- **Issue:** `ProjectSettings/ProjectSettings.asset:11` sets `defaultScreenOrientation: 4` (auto-rotation) with all four orientations allowed, so the HUD renders in portrait as well as landscape. In portrait on the 1080×2340 @ 400 dpi reference device the canvas is 978 reference units wide (`scaleFactor` 1.104). The joystick occupies x = 48…348 from the left (`VirtualJoystick.prefab`, anchor and pivot (0,0), `m_AnchoredPosition` (48,48), `m_SizeDelta` 300×300). The wheel's leftmost slot edge now sits 602 u from the right edge, i.e. at x = 376. The remaining gap is 28 u ≈ **12.4 dp**, against ~277 u ≈ 122 dp before this change.
- **Recommendation:** This still clears AC-22's 8 dp minimum, so it is not a spec violation, but 12 dp between two thumb-driven controls invites mis-taps on the narrow axis. Either reduce the arc radius for portrait (a `CanvasScaler` match closer to 1, or an orientation-aware radius on `CombatActionWheel`), or restrict the app to landscape in `ProjectSettings` if the two-thumb HUD was only ever intended for landscape — the latter is a requirement question and belongs to `/webkit-specify`.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: arc radius 420→380 u, start angle 96°→85°, step 18°→20° on the six slots in `Assets/Prefabs/UI/CombatActionWheel.prefab`; slot size, attack size and slot spacing all still clear their minimums (49.5 / 74.2 / 8.8 dp). Portrait joystick-to-wheel gap 12.6 dp → 35.0 dp. Test: `Assets/Tests/PlayMode/Input/TouchTargetTests.cs` `Finding02_JoystickAndWheel_KeepClearOfEachOtherInPortrait` (computed 12.6 dp on the old geometry against its 24 dp bar, passes at 35.0 dp now).

#### Finding #3

- **Finding:** Maintainability — `csc.rsp` suppresses an entire warning class for the default assembly instead of fixing seven annotations
- **File:** [`Assets/csc.rsp`](Assets/csc.rsp#L1)
- **Line:** 1
- **Issue:** `-nowarn:CS8632` silences "nullable annotation outside a `#nullable` context" for every script in the predefined assembly, not only for the seven occurrences in `Assets/Scripts/Data/GameDatabase.cs:36,40,290,293,305,317,329` that motivated it. AC-01 and SC-01 require 0 warnings from project scripts; satisfying that by suppression means any future `?` annotation added to a non-annotated file in the default assembly is accepted silently, and the criterion no longer measures what it was written to measure.
- **Recommendation:** Prefer a single `#nullable enable` at the top of `GameDatabase.cs`, which fixes the cause and leaves the warning active for everyone else. If T00001's ownership of that file is the blocker (it is why the suppression was chosen), keep `csc.rsp` but add a comment naming the file and the ticket that should remove it, so the suppression is removable rather than permanent.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: the removal condition is recorded in `spec.md` §14 Review findings and `task.md` §4 instead of inside the file. Deviation from the recommendation: Unity's `csc.rsp` does not support `#` comments — adding them made Roslyn parse each comment word as a source path and produced 348 CS1504/CS2001 errors, so the file is back to the bare `-nowarn:CS8632`. Test: a clean batch compile still reports 0 errors and 0 warnings.

### LOW

#### Finding #4

- **Finding:** Test coverage — the allocation test measures `OnDrag` only, not the component's per-frame `Update`
- **File:** [`Assets/Tests/PlayMode/Input/InputAllocationTests.cs`](Assets/Tests/PlayMode/Input/InputAllocationTests.cs#L70)
- **Line:** 70
- **Suggestion:** The assertion wraps `joystick.OnDrag(pointerData)` only, so `VirtualJoystick.Update()` — which runs in the player loop, outside the delegate — is never measured. The 20-frame warm-up also lets the alpha fade settle, after which `Update()` early-returns through `Mathf.Approximately`, so even an allocating branch there would be skipped. Add a second assertion that takes a `GC.GetAllocatedBytesForCurrentThread()` delta across the 300 frames with the joystick *idle* (alpha actively fading), which is the state in which `Update()` does real work, or expose the fade step so it can be driven inside the measured delegate.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: extracted `VirtualJoystick.StepAlphaFade(float)` from `Update` (behaviour-preserving; the `8f` literal became the named `AlphaFadeSpeed`) so the fade branch can be measured, and added `AC15_SC05_JoystickAlphaFade_AllocatesZeroBytesPerFrame`, which re-seeds alpha to idle outside the measured call so the live branch — not the early return — is measured on all 300 frames. Test: `Assets/Tests/PlayMode/Input/InputAllocationTests.cs` (its own guard caught the first attempt, where the component's `Update` finished the fade before measurement; passes now).

#### Finding #5

- **Finding:** Test robustness — the dp audit assumes `Scale With Screen Size` without asserting it
- **File:** [`Assets/Tests/PlayMode/Input/TouchTargetTests.cs`](Assets/Tests/PlayMode/Input/TouchTargetTests.cs#L36)
- **Line:** 36–40
- **Suggestion:** `ReferenceScaleFactor` reproduces the `ScaleWithScreenSize` formula from `scaler.referenceResolution` and `scaler.matchWidthOrHeight`. If the canvas is ever switched to `ConstantPixelSize` or `ConstantPhysicalSize`, both fields keep returning values and the audit silently computes a meaningless number instead of failing. Add `Assert.That(scaler.uiScaleMode, Is.EqualTo(CanvasScaler.ScaleMode.ScaleWithScreenSize))` before the calculation.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: `Assert.That(scaler.uiScaleMode, Is.EqualTo(CanvasScaler.ScaleMode.ScaleWithScreenSize))` added before the dp calculation (`Assets/Tests/PlayMode/Input/TouchTargetTests.cs:52-57`). Test: `TouchTargetTests` (passes; the audit now refuses to compute under any other scale mode).

#### Finding #6

- **Finding:** Build coverage — the iOS archive carries device slices only, so Simulator builds will not link
- **File:** [`Assets/Plugins/iOS/libe_sqlite3.a`](Assets/Plugins/iOS/libe_sqlite3.a)
- **Line:** n/a
- **Suggestion:** The committed fat archive holds three slices — ARM64, ARMv7 and ARMv7s (device). It has no x86_64 or arm64-simulator slice, so an iOS Simulator build fails at link time once anything references SQLite. MT-02 is a device build, so this blocks nothing today. Either add the simulator slice from `SQLitePCLRaw.lib.e_sqlite3.ios`'s `static/simulator/e_sqlite3.a`, or note "device builds only" beside the plugin so the next person does not debug a link error.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: added `Assets/Plugins/iOS/libe_sqlite3_sim.a` (x86, x86_64, arm64-simulator slices) and tagged both archives by SDK in `Assets/Editor/NativePluginSettings.cs` — device archive `SDK: DeviceSDK`, simulator archive `SDK: SimulatorSDK`, confirmed in both `.meta` files. Test: none — an Xcode link step, not reproducible here. Traced: both importers report `ios=True` with disjoint SDK settings, so each is selected only for its own target.

### INFO

- **Observation:** Resolved since v2 — this run re-checked both findings v2 left open and both are genuinely fixed in the working tree. v2 Finding #2 (`RemoveAllListeners` on shared buttons): `CombatActionWheel.cs:104-125,160-180` now caches one `UnityAction` per slot plus the primary handler and removes only those; the bind path is also correctly idempotent, since `RemoveListener(cached)` + `AddListener(cached)` cannot double-register the way the old per-call lambda could. v2 Finding #3 (`Screen.safeArea` every frame): `SafeAreaAdapter.cs:36-56` now tests width, height and orientation every frame and polls the native getter every 10th frame. v2 Finding #1 remains correctly fixed.
- **Observation:** `SafeAreaAdapter`'s poll interval introduces up to 10 frames (~167 ms at 60 FPS) of latency for a safe-area change that moves *without* a resolution or orientation change, such as a dynamic status bar. AC-05 only governs rotation, which still re-fits in one frame through the cheap branch, so this is within spec; it is recorded here because it is a deliberate behaviour trade-off that the next reader should not mistake for a bug.
- **Observation:** `Slot_5` sits at child y = 36.1 with a 56 u half-height, so it extends ~20 u below the wheel's own 660 u rect. There is no `RectMask2D` or `Mask` on the wheel, so nothing clips and UGUI still raycasts the slot normally; it remains inside the safe-area panel and on screen. Cosmetic only.
- **Observation:** `CombatActionWheel.EnsureSlotHandlers` rebuilds `m_SlotHandlers` when `m_SlotButtons.Length` changes. Any handlers already registered on the previous buttons would then be unreachable by `UnbindButtons`. `m_SlotButtons` is `[SerializeField]` with a getter-only `SlotButtons` property, so no public path changes the array length at runtime; this is noted as a latent edge, not a reachable defect.
- **Observation:** Pre-existing — `ProjectSettings/ProjectSettings.asset:61-64` permits all four orientations for a HUD designed around two thumbs. This predates the fix pass and is the condition that makes Finding #2 measurable; whether portrait is a supported orientation is a requirement question, not a code defect.
- **Observation:** Not reviewed — the 139-file committed branch diff (`6b3720e..9a9c59e`, +9095/-205) was reviewed in runs v1 and v2 and is unchanged by this pass. Also excluded: `Packages/packages-lock.json` and the four `ProjectSettings`/`Settings` assets that `git status` lists as modified but which carry no content hunks (line-ending normalisation from running the editor). The lock file was checked for consistency rather than read line by line: no removed package remains referenced, and every depth-0 entry still has a manifest entry.
- **Observation:** Specification clarification required — Improvements #1–#4 and Suggestion #1 were applied at the user's explicit request, outside the set `verify.md` approved. They are reviewed here on the same terms as the required fixes, but the package removal in particular (`com.unity.purchasing`, `com.unity.analytics`, `com.unity.ai.navigation`, `com.unity.timeline`, `com.unity.xr.legacyinputhelpers`, `com.unity.collab-proxy`) has no spec entry authorising or forbidding it; §4 Included never named them. Confirm with `/webkit-specify` if the package set should be pinned by the spec.

---

## Positive Feedback

- The dp audit in `TouchTargetTests.cs:36-40` models the reference device analytically rather than reading `Screen.dpi`, so it no longer depends on whatever resolution the test runner happens to use. That is the specific defect that let 28 dp targets pass as 64 dp, and the new form would have caught it.
- `AC12_PointerReleasedOutsideSlot_RaisesNothing` ends by completing a real tap on the same slot and asserting exactly one event. Without that step the two preceding zero-assertions would pass against a dead event path; adding it is what makes the test falsifiable rather than vacuous.
- `AC05_StaleAnchors_AreRefitWithinOneFrame` asserts that the seeded landscape fit differs from the expected fit before exercising the re-fit, so the test fails loudly if it is ever run in a configuration where it would otherwise be trivially satisfied.
- Fixing the CS8632 warnings through `csc.rsp` rather than editing `Assets/Scripts/Data/GameDatabase.cs` respected T00001's ownership boundary; Finding #3 is about making that suppression narrow and removable, not about the decision to avoid the file.
- `NativePluginSettings.Report()` logs the effective per-platform compatibility of every plugin, which turned an unverifiable claim about importer defaults into evidence that can be re-checked from a batch-mode log.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings. All six MEDIUM and LOW findings were closed in fix pass v3.1 at the user's request, leaving INFO observations only.

Finding #1, the `link.xml`, is closed by tracing rather than by a test: the stripping behaviour it guards against only occurs in an IL2CPP device build. Confirm it on the first real Android or iOS build.

<!-- Run history -->
- v3 — 2026-10-26 — reviewed the fix-pass v2.1 delta: 0 CRITICAL, 0 HIGH, 3 MEDIUM, 3 LOW — APPROVED WITH COMMENTS
- v2 — 2026-10-25 — re-run after refactoring Finding #1: 0 CRITICAL, 0 HIGH, 2 LOW open — APPROVED WITH COMMENTS
- v1 — 2026-10-25 — initial senior developer review: 0 CRITICAL, 0 HIGH, 1 MEDIUM, 2 LOW — APPROVED WITH COMMENTS
