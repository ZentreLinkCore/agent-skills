# Implementation Plan — Combat Action Wheel & HUD Layout Redesign

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | R00001 |
| Feature Name | Combat Action Wheel & HUD Layout Redesign |
| Specification | `.agents/specs/shaiya-mobile/R00001/spec.md` |
| Based on Spec Version | 1.2 |
| Plan Revision | 4 |
| Created Date | 2026-10-27 |
| Plan Status | Done |

> Plan Status is `Draft` while spec Q-01 and Q-02 are open. Neither blocks a task (both are one-line changes), so `/webkit-implement` may proceed once the user accepts the defaults.

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `shaiya-mobile` — resolved by `Assets/`, `ProjectSettings/` and `.agents/specs/shaiya-mobile/` ([project-gate.md](../../../rules/core/project-gate.md)) |
| Stack | Unity 6 URP, C#, Input System, UGUI, TMP; assemblies `Core`, `Input`, `UI` |
| Rules | `conditional/mobile-game.md`, `ui-design.md`, `testing.md`, `code-quality.md` |
| Reference implementation | `Assets/Scripts/Input/CombatActionWheel.cs` (handlers, arc layout) and `Assets/Scripts/UI/Hud/ResourceBar.cs` (cached char-buffer labels) |
| Builders | `Assets/Editor/ScaffoldBuilder.cs`, `Assets/Editor/HudStyleBuilder.cs` generate the scene and prefabs |
| Checks | Unity Test Runner: EditMode and PlayMode suites (`Assets/Tests/EditMode`, `Assets/Tests/PlayMode`) |
| Tests | NUnit; EditMode for pure logic, PlayMode `[UnityTest]` loads `Bootstrap` |
| Network / DB | none |

---

## 2. Reuse Map

| Component | Search | Found | Decision |
| --- | --- | --- | --- |
| Wheel | `rg CombatActionWheel shaiya-mobile/Assets` | `Input/CombatActionWheel.cs`, 7 test/builder files | EXTEND |
| Input façade | context.md v1 / `MobileInputManager.cs:30-40` | events `PrimaryAttack`, `ActionSlot` | EXTEND |
| Utility enum | `rg "enum Utility\|UtilityAction"` → no match | none | CREATE — nothing models utility intents |
| Utility bar | `rg SideUtility` → no match (context.md v1) | none | CREATE |
| Potion bar | `rg QuickPotion` → no match (context.md v1) | none | CREATE |
| HUD | `Assets/Scripts/UI/Hud/StatusHud.cs` | HP/MP/SP + card buttons | EXTEND |
| Text buffers | `ResourceBar.cs:10-23` | `SetCharArray` pattern | REUSE |
| Tactile feedback | `UI/TouchScaleFeedback.cs` | scale punch | REUSE |
| Joystick, safe area | context.md v1 | approved | REUSE, untouched |

---

## 3. File Change Map

| # | File | Action |
| --- | --- | --- |
| 1 | `Assets/Scripts/Input/UtilityAction.cs` | Create |
| 2 | `Assets/Scripts/Input/MobileInputManager.cs` | Modify |
| 3 | `Assets/Scripts/Input/CombatActionWheel.cs` | Modify |
| 4 | `Assets/Scripts/UI/Hud/SideUtilityBar.cs` | Create |
| 5 | `Assets/Scripts/UI/Hud/QuickPotionBar.cs` | Create |
| 6 | `Assets/Scripts/UI/Hud/StatusHud.cs` | Modify |
| 7 | `Assets/Editor/ScaffoldBuilder.cs` | Modify |
| 8 | `Assets/Editor/HudStyleBuilder.cs` | Modify |
| 9 | `Assets/Tests/EditMode/Input/CombatActionWheelArcTests.cs` | Modify |
| 10 | `Assets/Tests/EditMode/Input/CombatActionWheelTests.cs` | Modify |
| 11 | `Assets/Tests/EditMode/Input/CombatActionWheelCooldownTests.cs` | Modify |
| 12 | `Assets/Tests/EditMode/UI/HudShortcutTests.cs` | Create |
| 13 | `Assets/Tests/EditMode/UI/StatusHudPortraitTests.cs` | Create |
| 14 | `Assets/Tests/PlayMode/Input/TouchTargetTests.cs` | Modify |
| 15 | `Assets/Tests/PlayMode/Input/TouchFlowTests.cs` | Modify |
| 16 | `Assets/Editor/CardUIPrefabBuilder.cs` | Modify |
| 17 | `Assets/Tests/EditMode/UI/StatusHudTopLayoutTests.cs` | Create |

Each new `.cs` also gets its `.meta` file. Nothing under `Data/`, `UI/Cards/`, `Core/`, `VirtualJoystick.cs` or `SafeAreaAdapter.cs`.

---

## 4. Phase — Preparation

- [x] **TASK-01 — Add the `UtilityAction` enum**
  - **Files:** `Assets/Scripts/Input/UtilityAction.cs` (new).
  - **Change:** `public enum UtilityAction { Mount, Sprint, Rest, TargetSwitch }` in `ShaiyaMobile.Input`, XML-documented.
  - **Test:** None — a type with no behaviour; exercised by TASK-12.
  - **Covers:** FR-05 · **Depends on:** none
  - **Done when:** `Input` assembly compiles with 0 warnings.

---

## 5. Phase — Input layer

- [x] **TASK-02 — Extend `MobileInputManager`**
  - **Files:** `MobileInputManager.cs`.
  - **Change:** add `CurrentSkillPage` (`int`), `AutoAttackEnabled` (`bool`); events `SkillPageChanged(int)`, `AutoAttackToggled(bool)`, `UtilityActionTriggered(UtilityAction)`, `QuickSlot(int)`; methods `SetSkillPage(int)` (rejects outside `0`–`2` with a warning), `ToggleAutoAttack()`, `TriggerUtility(UtilityAction)`, `TriggerQuickSlot(int)` (rejects outside `0`–`3`). `SetMoveInput` is not changed (A-02). Update the `ActionSlot` doc to `0`–`7`.
  - **Test:** `CombatActionWheelTests.cs` assertions in TASK-10.
  - **Covers:** FR-02, FR-04, FR-05, FR-06 · **Depends on:** TASK-01
  - **Done when:** each method raises exactly one event, and invalid indexes raise none.

- [x] **TASK-03 — Dual arc, pages, Auto and per-page cooldown in `CombatActionWheel`**
  - **Files:** `CombatActionWheel.cs`.
  - **Change:**
    - `SlotCount = 8`, `InnerSlotCount = 4`, `PageCount = 3`.
    - Serialized `m_InnerRadius = 200`, `m_OuterRadius = 340`, inner start/step `95°/30°`, outer start/step `100°/25°`; keep the legacy `m_ArcRadius` fields removed from layout use only if no test reads them, otherwise keep as obsolete properties.
    - Keep `ComputeSlotPosition`; add `static Vector2 ComputeDualArcSlotPosition(int slot, Vector2 center, float innerR, float outerR, float innerStart, float innerStep, float outerStart, float outerStep, bool mirrored)`.
    - Add serialized `Button m_AutoButton`, `Button m_PageButton`, `TMP_Text m_PageLabel`; bind with cached delegates in `BindButtons`/`UnbindButtons`.
    - Add `float[PageCount * SlotCount]` cooldown storage; keep `SetCooldown(int,float)` (current page), add `SetCooldown(int page, int slot, float fill)`; on page change rewrite overlays.
    - `ApplyArcLayout()` positions Auto and page buttons (mirror-aware).
    - `IsValidSlot` bound becomes `SlotCount` (8).
  - **Test:** TASK-09, TASK-10, TASK-11.
  - **Covers:** FR-01, FR-02, FR-03, FR-04, FR-08 · **Depends on:** TASK-02
  - **Done when:** AC-01–AC-10 pass in EditMode.

---

## 6. Phase — UI layer

- [x] **TASK-04 — `SideUtilityBar`**
  - **Files:** `Assets/Scripts/UI/Hud/SideUtilityBar.cs` (new).
  - **Change:** four serialized `Button`s mapped to `UtilityAction`; cached delegates; calls `MobileInputManager.Instance?.TriggerUtility`; `TouchScaleFeedback` on each.
  - **Test:** `HudShortcutTests.cs` (TASK-12).
  - **Covers:** FR-05, FR-08 · **Depends on:** TASK-02
  - **Done when:** AC-11 passes.

- [x] **TASK-05 — `QuickPotionBar`**
  - **Files:** `Assets/Scripts/UI/Hud/QuickPotionBar.cs` (new).
  - **Change:** four `Button`s + `TMP_Text` count labels; `SetCount(int,int)` through `SetCharArray` with a cached buffer, alpha `0.4` at count `0`; click calls `TriggerQuickSlot`.
  - **Test:** `HudShortcutTests.cs` (TASK-12).
  - **Covers:** FR-06, FR-08 · **Depends on:** TASK-02
  - **Done when:** AC-12 and AC-13 pass.

- [x] **TASK-06 — `StatusHud` portrait frame and level**
  - **Files:** `StatusHud.cs`.
  - **Change:** add optional `Image? portraitFrame`, `TMP_Text? levelLabel`; in `OnStateChanged` write `_stateProvider.Level` through a cached char buffer. HP/MP/SP code untouched.
  - **Test:** `StatusHudPortraitTests.cs` (TASK-12).
  - **Covers:** FR-07 · **Depends on:** none
  - **Done when:** AC-14 passes; existing `HudVisualTests` still pass.

---

## 7. Phase — Scene and prefabs

- [x] **TASK-07 — `ScaffoldBuilder`**
  - **Files:** `Assets/Editor/ScaffoldBuilder.cs`.
  - **Change:** build 8 slot buttons and 8 cooldown overlays, the Auto button, the page badge, and wire them into `CombatActionWheel`; keep the attack button ≥ 72 dp and every other control ≥ 48 dp; add `SideUtilityBar` and `QuickPotionBar` to `HUDCanvas`.
  - **Test:** PlayMode TASK-14, TASK-15.
  - **Covers:** FR-01, FR-02, FR-05, FR-06, FR-08 · **Depends on:** TASK-03, TASK-04, TASK-05
  - **Done when:** running the builder regenerates `Bootstrap.unity` and the prefabs with no console errors, and the scene contains 8 slots.

- [x] **TASK-08 — `HudStyleBuilder`**
  - **Files:** `Assets/Editor/HudStyleBuilder.cs`.
  - **Change:** style the portrait frame, Auto highlight, page badge, utility icons and potion slots with the existing placeholder sprites and `CardPalette` colours; assign `portraitFrame` and `levelLabel` on `StatusHud`.
  - **Test:** `HudVisualTests` (existing PlayMode) re-run.
  - **Covers:** FR-07 · **Depends on:** TASK-06, TASK-07
  - **Done when:** no missing-reference warnings in Play Mode.

---

## 8. Phase — Validation

- [x] **TASK-09 — Arc geometry tests**
  - **Files:** `CombatActionWheelArcTests.cs`.
  - **Change:** assert inner distance `200`, outer `340`, mirror symmetry, and ≥ 8 dp separation between neighbours at the reference scale.
  - **Covers:** AC-01, AC-02, AC-03, AC-16 · **Depends on:** TASK-03
  - **Done when:** passing.

- [x] **TASK-10 — Page, slot and Auto tests**
  - **Files:** `CombatActionWheelTests.cs`.
  - **Change:** page cycle `0→1→2→0` and labels; `ActionSlot(5)` stays `5` on page 2; slot `8` rejected; Auto toggles; joystick movement leaves Auto on.
  - **Covers:** AC-04, AC-05, AC-06, AC-09, AC-10, EC-01 · **Depends on:** TASK-03
  - **Done when:** passing.

- [x] **TASK-11 — Per-page cooldown tests**
  - **Files:** `CombatActionWheelCooldownTests.cs`.
  - **Change:** stored fill `0.6` on page 1 appears on switch; invalid page or slot logs one warning and changes nothing; fill clamped to `0`–`1`.
  - **Covers:** AC-07, AC-08 · **Depends on:** TASK-03
  - **Done when:** passing.

- [x] **TASK-12 — HUD shortcut and portrait tests**
  - **Files:** `HudShortcutTests.cs`, `StatusHudPortraitTests.cs` (new).
  - **Change:** each utility button raises its enum once; potion slot 2 raises `QuickSlot(2)`; `SetCount(0,0)` dims the label; `Level == 7` writes `7`.
  - **Covers:** AC-11, AC-12, AC-13, AC-14 · **Depends on:** TASK-04, TASK-05, TASK-06
  - **Done when:** passing.

- [x] **TASK-13 — Extend `TouchTargetTests`**
  - **Files:** `TouchTargetTests.cs`.
  - **Change:** include Auto, page badge, 8 slots, utility and potion buttons in the ≥ 48 dp and ≥ 30 dp-clearance audits, keeping the reference device model.
  - **Covers:** AC-15, AC-16, EC-06, SC-01 · **Depends on:** TASK-07
  - **Done when:** passing in landscape and portrait.

- [x] **TASK-14 — Extend `TouchFlowTests` and re-run allocation test**
  - **Files:** `TouchFlowTests.cs`.
  - **Change:** with a card modal open, tapping a control beneath it raises no event; run `InputAllocationTests` unchanged with the new scene.
  - **Covers:** AC-17, AC-18, SC-03 · **Depends on:** TASK-07
  - **Done when:** passing; 0 B per frame.

- [x] **TASK-15 — Apply the corrected arc defaults (spec 1.0 Minor, 2026-10-31)**
  - **Files:** `HudStyleBuilder.cs`, `CombatActionWheel.cs` (serialized defaults), `CombatActionWheelArcTests.cs`.
  - **Change:** inner radius `200` with step `40°`, outer radius `340`; one shared set of values, which the arc test reads from the built prefab.
  - **Covers:** AC-01, AC-02, AC-16, SC-02 · **Depends on:** TASK-03, TASK-08
  - **Done when:** the prefab carries 200/340 and 40°, and `CombatActionWheelArcTests` plus `TouchTargetTests` pass.

- [x] **TASK-16 — Nine skill slots and eight quick slots (spec 1.1)**
  - **Files:** `CombatActionWheel.cs` (`SlotCount = 9`), `MobileInputManager.cs` (`QuickSlotCount = 8`), `ScaffoldBuilder.cs` (9 slot buttons, 2 × 4 potion grid), `CombatActionWheelTests.cs`, `CombatActionWheelCooldownTests.cs`, `CombatActionWheelArcTests.cs`.
  - **Change:** slots `0`–`8` with `4`–`8` on the outer arc; quick slots `0`–`7`; bounds tests at `9` and `8`.
  - **Test:** `CombatActionWheelTests` (`IsValidSlot` 0–8, `RaiseActionSlot(9)` rejected, `TriggerQuickSlot(8)` rejected), `CombatActionWheelCooldownTests` (`SetCooldown(slotIndex: 9)` warns), `CombatActionWheelArcTests` (slots 4–8 at the outer radius).
  - **Covers:** FR-01, FR-02, FR-06, AC-02, AC-06, AC-08 · **Depends on:** TASK-03, TASK-05
  - **Done when:** those tests pass and the built prefabs carry 9 wheel slots and 8 potion buttons.

- [x] **TASK-17 — Top HUD placeholders (spec 1.1)**
  - **Files:** `CardUIPrefabBuilder.cs` (target frame, minimap frame, 2 × 3 top-right menu), `StatusHud.cs` (FR-09 fields and the Skill / Quest / Set log listeners), `StatusHudTopLayoutTests.cs` (new).
  - **Change:** per FR-09; menu buttons `MinTouchTarget` square on a 58 dp step.
  - **Test:** `StatusHudTopLayoutTests` (frames and buttons exist and are wired), PlayMode `CardTouchTargetTests` (≥ 48 dp, ≥ 8 dp).
  - **Covers:** FR-09, AC-19, EC-08 · **Depends on:** TASK-06
  - **Done when:** both tests pass after `Shaiya/Build Scaffold Assets`.

- [x] **TASK-18 — Potion bar portrait layout (spec 1.1)**
  - **Files:** `QuickPotionBar.cs` (landscape / portrait positions, `ApplyLayout`), `ScaffoldBuilder.cs` (rows y 276 / 132 landscape, 854 / 710 portrait), `HudShortcutTests.cs`, `TouchTargetTests.cs`.
  - **Change:** per FR-06 and AC-20.
  - **Test:** `HudShortcutTests.QuickPotionBar_ApplyLayout_SwitchesBetweenLandscapeAndPortraitPositions`, PlayMode `TouchTargetTests.R00001_WheelUtilityAndPotionBars_ClearEdgesAndEachOtherInBothOrientations`.
  - **Covers:** FR-06, AC-20, EC-06 · **Depends on:** TASK-05, TASK-07
  - **Done when:** both tests pass.

- [x] **TASK-19 — Cancel Auto-Attack on joystick movement (spec 1.2)**
  - **Files:** `MobileInputManager.cs`, `CombatActionWheelTests.cs`.
  - **Change:** in `SetMoveInput`, when `input != Vector2.zero` and `m_AutoAttackEnabled`, set it `false` and raise `AutoAttackToggled(false)` once (D-08). Replace `SetMoveInput_DoesNotClearAutoAttack` (it asserts the retired A-02) with tests for AC-10, AC-21 and EC-09.
  - **Test:** `CombatActionWheelTests`: Auto on, then 3 non-zero `SetMoveInput` calls → `AutoAttackEnabled == false` and exactly one `AutoAttackToggled(false)`; Auto on, then `SetMoveInput(Vector2.zero)` → still on, no event; Auto toggled on during held non-zero input, then the next non-zero frame → off.
  - **Covers:** FR-04, AC-10, AC-21, EC-09, D-08 · **Depends on:** TASK-02
  - **Done when:** those tests pass and `InputAllocationTests` still shows 0 B per frame for a held joystick.

- [x] **TASK-20 — AUTO highlight follows `AutoAttackToggled` (spec 1.2)**
  - **Files:** `CombatActionWheel.cs`, `TouchFlowTests.cs`.
  - **Change:** the wheel subscribes to `MobileInputManager.AutoAttackToggled` in `Start` (unsubscribes in `OnDestroy`, using the same manager it subscribed to) and calls `RefreshAutoHighlight` from it (D-08).
  - **Test:** PlayMode `TouchFlowTests`: tap `AutoButton` on, publish a non-zero move → the AUTO fill equals the idle colour and the caption is white (AC-10).
  - **Covers:** FR-04, AC-10, D-08 · **Depends on:** TASK-19
  - **Done when:** that test passes and the existing AUTO tests still pass.

---

## 9. Acceptance Walk

| AC | Exercised by | Task |
| --- | --- | --- |
| AC-01, AC-02, AC-03 | `CombatActionWheelArcTests` | TASK-09 |
| AC-04, AC-05, AC-06 | `CombatActionWheelTests` | TASK-10 |
| AC-07, AC-08 | `CombatActionWheelCooldownTests` | TASK-11 |
| AC-09, AC-10 | `CombatActionWheelTests` | TASK-10 |
| AC-11, AC-12, AC-13, AC-14 | `HudShortcutTests`, `StatusHudPortraitTests` | TASK-12 |
| AC-15, AC-16 | `TouchTargetTests` | TASK-13 |
| AC-17, AC-18 | `InputAllocationTests`, `TouchFlowTests` | TASK-14 |
| AC-02, AC-06, AC-08 (v1.1 bounds) | `CombatActionWheelArcTests`, `CombatActionWheelTests`, `CombatActionWheelCooldownTests` | TASK-16 |
| AC-19 | `StatusHudTopLayoutTests`, `CardTouchTargetTests` | TASK-17 |
| AC-20 | `HudShortcutTests`, `TouchTargetTests` | TASK-18 |
| AC-10, AC-21 (v1.2) | `CombatActionWheelTests`, `TouchFlowTests` | TASK-19, TASK-20 |
| MT-01–MT-03 | manual in Play Mode (landscape, mirrored, portrait) | TASK-14 |

---

## 10. Commands for the User

1. Unity Editor: run the scaffold builder menu item (`ScaffoldBuilder`) then `HudStyleBuilder` to regenerate `Bootstrap.unity` and prefabs, and commit the regenerated assets with their `.meta` files.
2. Unity Test Runner: run **EditMode** then **PlayMode**.
3. Rollback: `git checkout -- Assets/` on the ticket branch.

---

## 11. Plan Change Log

| Revision | Date | Spec Version | Change | Sections |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-27 | 1.0 | Created plan | All |
| 2 | 2026-10-31 | 1.0 | Added TASK-15 for the Case 1 inner-step correction (verify v1) | §8 Validation |
| 3 | 2026-10-31 | 1.1 | Spec 1.1 (Major): added TASK-16 (9 / 8 slot counts), TASK-17 (top HUD), TASK-18 (portrait potion layout) | Metadata, §3, §8, §9 |
| 4 | 2026-10-31 | 1.2 | Spec 1.2 (Major, Q-02 answered): added TASK-19 (cancel Auto on move) and TASK-20 (highlight follows the event); TASK-10's "joystick leaves Auto on" is superseded by TASK-19 (ticked tasks are not edited) | Metadata, §8, §9 |
