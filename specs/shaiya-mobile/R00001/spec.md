# Feature Specification — Combat Action Wheel & HUD Layout Redesign

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | R00001 |
| Feature Name | Combat Action Wheel & HUD Layout Redesign |
| Created Date | 2026-10-27 |
| Specification Version | 1.2 |
| Status | Done |

> **R-ticket note:** `R00001` is a redesign ticket. It supersedes the combat-control layout built in T00002 (FR-04) and the HUD layout built in T00003. T00002's joystick (FR-03), safe area (FR-02) and frame-rate policy (FR-06) are **kept unchanged**.

---

## 1. Overview

- **What is being built:** A redesigned right-thumb combat cluster: a dual concentric skill arc (9 slots per page: 4 inner + 5 outer), a 3-page skill switcher (`1/3`), an Auto-Attack toggle, a utility bar (Mount, Sprint, Rest, Target Switch) in a button block beside the arc, an 8-slot potion quick-bar (2 × 4), and a classic-Shaiya top HUD: portrait frame with level, a target frame, a minimap frame and a top-right menu (v1.1).
- **Problem it solves:** The T00002 wheel is a single arc of 6 slots with no pagination, no auto-attack, no consumable shortcut and no utility shortcuts, so a Shaiya character with more than 6 skills cannot be played one-handed-per-thumb.
- **Why this feature exists:** The product owner supplied two reference layouts (Shaiya mobile HUD and a concentric-arc skill cluster) and asked that the existing joystick and skill side be kept and enhanced, not replaced.

---

## 2. Objective

### Main Goals

1. Replace the single 6-slot arc with an inner arc (4 slots) and an outer arc (5 slots) around the primary attack button.
2. Add a skill page switcher giving 3 pages × 9 slots = 27 logical slots.
3. Add an Auto-Attack toggle and publish its state.
4. Add the utility bar and potion quick-bar and publish their events.
5. Dress the HUD in the Shaiya portrait frame without changing its data flow.
6. Lay out the classic top HUD (target frame, minimap frame, top-right menu) as placeholders the data tickets fill later (v1.1).

### Expected Outcome

In Play Mode on `Bootstrap.unity` the player sees the dual arc, taps the `1/3` badge to cycle pages, taps `AUTO` to toggle the auto-attack state, taps a potion or utility button and sees the matching event published. Every control is reachable with the right thumb, ≥ 48 dp, and clear of the gesture insets.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Every new interactive control meets the minimum touch size | ≥ 48 dp; attack button stays ≥ 72 dp | `Assets/Tests/PlayMode/Input/TouchTargetTests.cs` (extended) |
| SC-02 | No two slot buttons overlap and gaps hold | ≥ 8 dp between neighbouring controls | `Assets/Tests/EditMode/Input/CombatActionWheelArcTests.cs` (extended) |
| SC-03 | Input layer allocates nothing per frame with the new controls | 0 B GC alloc per frame over 300 frames | `Assets/Tests/PlayMode/Input/InputAllocationTests.cs` (existing, re-run) |
| SC-04 | Page switching refreshes cooldown overlays immediately | overlays show the incoming page's stored fill in the same frame | `Assets/Tests/EditMode/Input/CombatActionWheelCooldownTests.cs` (extended) |
| SC-05 | All EditMode and PlayMode suites pass | 100% pass | Unity Test Runner |

---

## 3. Background and Motivation

- **Current limitation:** `CombatActionWheel.SlotCount = 6` on one arc (`CombatActionWheel.cs:17`), a single `m_ArcRadius` (`:41`), no page, auto-attack, potion or utility concept. `MobileInputManager` exposes only `MoveInput`, `PrimaryAttack`, `ActionSlot` (`MobileInputManager.cs:30-40`).
- **Business or technical reason:** Shaiya skills exceed 6 per character; the product owner approved the joystick and skill side as the base and asked for the concentric arc, switcher and auto-attack.
- **Why this solution is needed:** Extending the existing classes keeps T00002/T00003 tests valid and avoids a parallel input stack ([system-awareness.md §3](../../../rules/conditional/system-awareness.md)).

---

## 4. Scope

### Included

- Dual-arc slot layout, 9 slots per page (4 inner + 5 outer), in `CombatActionWheel`.
- Skill page state (3 pages) and switcher button; per-page cooldown storage.
- Auto-Attack toggle button and `AutoAttackToggled(bool)` event; moving the joystick cancels Auto-Attack (v1.2).
- `SideUtilityBar` (Mount, Sprint, Rest, Target Switch) and `UtilityAction` event.
- `QuickPotionBar` (8 slots, 2 × 4 grid, landscape and portrait positions) with count labels and `QuickSlot(int)` event.
- `StatusHud` portrait frame and level label.
- Top HUD placeholders on `StatusHud` (v1.1): target frame (portrait, name, level, HP bar), minimap frame (location and coordinate labels, compass), and a top-right menu of 6 buttons (Bag, Char, Mall open their cards; Skill, Quest, Set log only until their cards exist).
- Scaffold/builder updates so `Bootstrap.unity` and the wheel prefab contain the new controls.
- Extension of the existing tests.

### Not Included

- **Executing** attacks, skills, potions, mount, sprint, rest or target switching — deferred to T00006; this ticket only publishes events.
- Auto-attack target search and the loop that attacks — T00006.
- Binding slots to `SkillDef` records and showing skill icons from data — T00006.
- EXP bar — `IPlayerStateProvider` has no experience field (`IPlayerStateProvider.cs:106-121`); the data arrives with T00005.
- Live data in the target frame and minimap (target selection, map position) — T00005 / T00006; this ticket shows placeholder text.
- Skill, Quest and Settings cards — no card exists yet; their menu buttons only log.
- Clock, "Nearby Targets" list and chat — not requested.
- Joystick changes — approved as-is.
- Real Shaiya texture extraction — T00004; this ticket uses placeholder sprites already in `Assets/Art/`.

---

## 5. User Flow

### Flow 1 — Cast a skill from the dual arc (Player)

**Entry point:** `Assets/Scenes/Bootstrap.unity` in Play Mode, or a device build.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps an inner-arc slot (index 0–3) | `CombatActionWheel` raises the slot on `MobileInputManager` | `ActionSlot(n)` published with `n` in `0`–`3` |
| 2 | Taps an outer-arc slot (index 4–8) | same | `ActionSlot(n)` published with `n` in `4`–`8` |

**Failure paths:**

- Slot index outside `0`–`8`: rejected, `Debug.LogWarning`, no event.
- Touch begins over a card modal: consumed by the modal, no event.

### Flow 2 — Switch skill page (Player)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps the `1/3` badge | Page advances `0 → 1 → 2 → 0`; badge text updates to `2/3`, `3/3`, `1/3` | `SkillPageChanged(page)` published |
| 2 | Observes slots | Each overlay shows the stored cooldown fill of the incoming page | Cooldowns are correct in the same frame |

**Failure paths:** a page index outside `0`–`2` passed programmatically is rejected, logged, and the page is unchanged.

### Flow 3 — Toggle Auto-Attack (Player)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps `AUTO` | State flips; button shows the active highlight | `AutoAttackToggled(true)` |
| 2 | Taps `AUTO` again | State flips back | `AutoAttackToggled(false)` |
| 3 | With `AUTO` on, moves the joystick outside its dead zone (v1.2) | `MobileInputManager` clears Auto-Attack on the first non-zero `MoveInput` | `AutoAttackToggled(false)` raised once; `AUTO` shows the idle fill and white caption |

### Flow 4 — Use a potion or utility button (Player)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps potion slot *n* | `QuickPotionBar` raises it | `QuickSlot(n)` for `n` in `0`–`7` |
| 2 | Taps a utility button | `SideUtilityBar` raises it | `UtilityAction(Mount\|Sprint\|Rest\|TargetSwitch)` |

**Failure paths:** a potion slot with count `0` still publishes (the combat layer decides, T00006), and shows a dimmed count label.

---

## 6. Functional Requirements

### FR-01 — Dual concentric arc

- **Requirement ID:** FR-01
- **Description:** The wheel must render 9 slots on two arcs around the primary attack button.
- **Expected Behavior:** `CombatActionWheel.SlotCount` becomes `9` (`InnerSlotCount = 4`). Slots `0`–`3` sit on the inner radius, slots `4`–`8` on the outer radius, both computed by a pure static function from serialized `m_InnerRadius`, `m_OuterRadius`, per-arc start and step angles, and the mirror flag. `MirrorForLeftHand` mirrors both arcs and every new control; `ApplyArcLayout()` publishes the handedness through `MobileInputManager.SetHandedness(bool)` / `HandednessChanged`, which the utility bar follows (D-06).
- **Verified by:** AC-01, AC-02, AC-03

### FR-02 — Skill page switcher

- **Requirement ID:** FR-02
- **Description:** The wheel must offer 3 pages of 9 slots.
- **Expected Behavior:** `PageCount = 3`. A badge button shows `<page+1>/3`. Tapping it advances the page cyclically and raises `SkillPageChanged(int)`. `ActionSlot(n)` stays page-local (`0`–`8`); consumers combine it with `MobileInputManager.CurrentSkillPage` as `page * CombatActionWheel.SlotCount + n`.
- **Verified by:** AC-04, AC-05, AC-06

### FR-03 — Per-page cooldown overlays

- **Requirement ID:** FR-03
- **Description:** Cooldown fill must survive page changes.
- **Expected Behavior:** The wheel stores a fill value per (page, slot). `SetCooldown(int slotIndex, float fill)` keeps its current meaning and targets the current page; `SetCooldown(int page, int slotIndex, float fill)` targets any page. On a page change the overlays are rewritten from storage in the same call. Fill is clamped to `0`–`1`.
- **Verified by:** AC-07, AC-08

### FR-04 — Auto-Attack toggle

- **Requirement ID:** FR-04
- **Description:** The system must provide an Auto-Attack toggle.
- **Expected Behavior:** `MobileInputManager.AutoAttackEnabled` (`bool`) and event `AutoAttackToggled(bool)`. Each tap flips the state and raises the event once. **Moving cancels Auto-Attack (v1.2):** when `MobileInputManager.SetMoveInput` receives a value other than `Vector2.zero` while `AutoAttackEnabled` is `true`, it sets the state to `false` and raises `AutoAttackToggled(false)` exactly once; further non-zero frames raise nothing. A zero `MoveInput` (thumb inside the joystick dead zone, or released) never cancels. The `AUTO` highlight and caption follow `AutoAttackToggled`, whoever changed the state (D-08).
- **Verified by:** AC-09, AC-10, AC-21

### FR-05 — Utility bar

- **Requirement ID:** FR-05
- **Description:** The system must provide Mount, Sprint, Rest and Target Switch buttons.
- **Expected Behavior:** Enum `UtilityAction { Mount, Sprint, Rest, TargetSwitch }` in the `Input` assembly. `SideUtilityBar` (UI assembly) raises `MobileInputManager.TriggerUtility(UtilityAction)`, published as `UtilityActionTriggered(UtilityAction)`.
- **Verified by:** AC-11

### FR-06 — Potion quick-bar

- **Requirement ID:** FR-06
- **Description:** The system must provide 8 consumable quick slots (2 rows × 4) at the bottom of the screen.
- **Expected Behavior:** `QuickPotionBar` raises `MobileInputManager.TriggerQuickSlot(int)` for indices `0`–`7` (`QuickSlotCount = 8`), published as `QuickSlot(int)`. The bar holds serialized landscape and portrait positions and applies the portrait set while its rect is taller than wide, lifting the grid above the joystick and wheel. `SetCount(int index, int count)` updates the label without allocating per call beyond a cached char buffer; a count of `0` dims the label.
- **Verified by:** AC-12, AC-13, AC-20

### FR-07 — HUD portrait frame

- **Requirement ID:** FR-07
- **Description:** The HUD must show a portrait frame and the level beside the HP/MP/SP bars.
- **Expected Behavior:** `StatusHud` gains optional `portraitFrame` (`Image`) and `levelLabel` (`TMP_Text`). `OnStateChanged` writes `IPlayerStateProvider.Level` into the label through a cached char buffer. HP/MP/SP wiring is unchanged.
- **Verified by:** AC-14

### FR-09 — Top HUD placeholders (v1.1)

- **Requirement ID:** FR-09
- **Description:** The HUD must show the classic top layout: target frame, minimap frame and top-right menu.
- **Expected Behavior:** `StatusHud` gains optional `targetFrame`, `targetPortrait`, `targetNameLabel`, `targetLevelLabel`, `targetHpBar`, `minimapFrame`, `mapLocationLabel`, `mapCoordsLabel`, `settingsButton`, `skillsButton`, `questsButton`. The target frame and minimap show builder placeholder text until T00005 / T00006 supply data. The menu sits in 2 rows of 3 left of the minimap: Bag, Char, Mall open their existing cards; Skill, Quest, Set log a click and open nothing. Every menu button is ≥ 48 dp with ≥ 8 dp between neighbours.
- **Verified by:** AC-19

### FR-08 — Touch rules preserved

- **Requirement ID:** FR-08
- **Description:** The new controls must follow the T00002 touch rules.
- **Expected Behavior:** All new controls are UGUI `Button`s (so `EventSystem` blocks them under card modals), ≥ 48 dp, ≥ 30 dp clear of the safe-area edges, with `TouchScaleFeedback`.
- **Verified by:** AC-15, AC-16

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | No credentials, network calls or persisted data are introduced | 0 new network or storage calls |
| NFR-02 | Performance | Tapping any control and switching pages allocates no managed memory after warm-up; labels use cached char buffers | 0 B GC alloc per frame over 300 frames |
| NFR-03 | Scalability | Slot and page counts are constants; raising them requires no change to `MobileInputManager` | `PageCount` and `SlotCount` are the only edits |
| NFR-04 | Maintainability | Existing `PrimaryAttack` / `ActionSlot` / `ComputeSlotPosition` signatures are kept | T00002 tests compile unchanged except where §12 extends them |
| NFR-05 | Reliability | A rapid double tap on `AUTO` or the page badge never leaves the label and the state out of step | label text equals state after every tap |

---

## 8. Technical Design

### Architecture

- **Where it fits:** `shaiya-mobile/`, layers `Input` and `UI` ([project-gate.md](../../../rules/core/project-gate.md): `shaiya-mobile`).
- **Pattern followed:** the existing façade — widgets call `MobileInputManager.Trigger*`, consumers subscribe to events (T00002 D-03). Reference: `CombatActionWheel.cs`, `MobileInputManager.cs`.

| Component | Status | Path |
| --- | --- | --- |
| `CombatActionWheel` | Extended | `Assets/Scripts/Input/CombatActionWheel.cs` |
| `MobileInputManager` | Extended | `Assets/Scripts/Input/MobileInputManager.cs` |
| `UtilityAction` enum | New | `Assets/Scripts/Input/UtilityAction.cs` |
| `SideUtilityBar` | New | `Assets/Scripts/UI/Hud/SideUtilityBar.cs` |
| `QuickPotionBar` | New | `Assets/Scripts/UI/Hud/QuickPotionBar.cs` |
| `StatusHud` | Extended | `Assets/Scripts/UI/Hud/StatusHud.cs` |
| `ScaffoldBuilder`, `HudStyleBuilder`, `CardUIPrefabBuilder` | Extended | `Assets/Editor/ScaffoldBuilder.cs`, `Assets/Editor/HudStyleBuilder.cs`, `Assets/Editor/CardUIPrefabBuilder.cs` |
| `VirtualJoystick`, `SafeAreaAdapter`, `ResourceBar`, `TouchScaleFeedback` | Reused | unchanged |

### Frontend

**Components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| Dual-arc wheel | `CombatActionWheel` prefab | Extended | Attack button, 9 slots, Auto button, page badge |
| Utility bar | `Hud/SideUtilityBar` prefab | New | 4 buttons in the button block left of the arc, mirrored with the wheel |
| Potion bar | `Hud/QuickPotionBar` prefab | New | 8 buttons (2 × 4), bottom-centre in landscape, above the thumb controls in portrait |
| Portrait frame | `Hud/StatusHud` prefab | New | Top-left frame + level label |
| Top HUD | `Hud/StatusHud` prefab, built by `CardUIPrefabBuilder` | New | Target frame, minimap frame, 6-button top-right menu (FR-09) |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `CurrentSkillPage` | `MobileInputManager` | `int` (0–2) | Page badge tap |
| `AutoAttackEnabled` | `MobileInputManager` | `bool` | `AUTO` tap |
| Cooldown fills | `CombatActionWheel` | `float[PageCount * SlotCount]` (27) | `SetCooldown` |
| `LeftHanded` | `MobileInputManager` | `bool` | `ApplyArcLayout()` / wheel `Start` |

**Layout defaults (serialized, tunable):** inner radius `200`, start `76°`, step `40°` (at radius `200`, a step under ~38° puts 48 dp slots closer than AC-16's 8 dp); outer radius `340`, start `82°`, step `28°`; arc centre `(-104, 74)` from a wheel root inset `(-80, 140)`; canvas reference `1920 × 1080` (A-03).

**Event contract (all on `MobileInputManager`)**

| Member | Type | Raised by |
| --- | --- | --- |
| `ActionSlot` | `event Action<int>` (0–8, page-local) | `CombatActionWheel` |
| `SkillPageChanged` | `event Action<int>` (0–2) | `CombatActionWheel` |
| `AutoAttackToggled` | `event Action<bool>` | `CombatActionWheel` (tap); `MobileInputManager.SetMoveInput` (cancel on move, v1.2) |
| `UtilityActionTriggered` | `event Action<UtilityAction>` | `SideUtilityBar` |
| `QuickSlot` | `event Action<int>` (0–7) | `QuickPotionBar` |
| `HandednessChanged` | `event Action<bool>` | `CombatActionWheel` (via `SetHandedness`) |

**API interaction** — N/A: no network calls (T00005).

### Backend

N/A — no server-side component, endpoint or class; the Shaiya server is not touched.

### Database

N/A — nothing is persisted or read from `gamedefs.db`.

**Processing logic**

1. `CombatActionWheel.Start()` binds the attack, 9 slot, Auto and page buttons with cached delegates (as `EnsureSlotHandlers` does today).
2. A page tap computes `(page + 1) % PageCount`, updates the badge, rewrites the overlays from storage, then calls `MobileInputManager.SetSkillPage`.
3. An Auto tap flips `AutoAttackEnabled` via `MobileInputManager.ToggleAutoAttack()`. A non-zero `MoveInput` while Auto is on clears it inside `MobileInputManager.SetMoveInput` and raises `AutoAttackToggled(false)` (v1.2). The wheel subscribes to `AutoAttackToggled` in `Start` and refreshes the highlight and caption from it, so a cancel from the joystick is shown too (D-08).
4. `ComputeSlotPosition` is kept; a new pure `ComputeDualArcSlotPosition(int slot, …)` selects the inner or outer radius by `slot < InnerSlotCount`.

---

## 9. Implementation Plan

See `plan.md` in this ticket folder.

---

## 10. Acceptance Criteria

| ID | Given | When | Then |
| --- | --- | --- | --- |
| AC-01 | defaults, not mirrored | slots 0–3 are positioned | each lies at distance `200 ± 0.01` from the arc centre |
| AC-02 | defaults, not mirrored | slots 4–8 are positioned | each lies at distance `340 ± 0.01` from the arc centre |
| AC-03 | `MirrorForLeftHand = true` | any slot is positioned | its x equals the unmirrored x negated, y unchanged |
| AC-04 | page `0` | the badge is tapped | `CurrentSkillPage == 1`, label `2/3`, `SkillPageChanged(1)` raised once |
| AC-05 | page `2` | the badge is tapped | `CurrentSkillPage == 0`, label `1/3` |
| AC-06 | any page | slot 5 is tapped | `ActionSlot(5)` is raised, never `ActionSlot(5 + 9 × page)` |
| AC-07 | page 1 slot 3 has fill `0.6` stored, current page `0` | the page changes to `1` | overlay 3 `fillAmount == 0.6` in the same frame |
| AC-08 | any state | `SetCooldown(page: 3, …)` or `SetCooldown(slotIndex: 9, …)` is called | no state change and one warning logged |
| AC-09 | `AutoAttackEnabled == false` | `AUTO` is tapped | `AutoAttackEnabled == true`, `AutoAttackToggled(true)` raised once |
| AC-10 | `AutoAttackEnabled == true` | the joystick publishes `MoveInput != Vector2.zero` on 3 consecutive frames | `AutoAttackEnabled == false`; `AutoAttackToggled(false)` raised exactly once; the `AUTO` button shows the idle fill and the idle (white) caption (v1.2; was "still `true`") |
| AC-11 | the utility bar | each of the 4 buttons is tapped | `UtilityActionTriggered` is raised once with the matching enum value |
| AC-12 | the potion bar | slot 2 is tapped | `QuickSlot(2)` is raised once |
| AC-13 | slot 0 count set to `0` | `SetCount(0, 0)` runs | label reads `0` and its alpha is `< 1` |
| AC-14 | provider `Level == 7` | `StateChanged` fires | the level label reads `7` |
| AC-15 | the reference device (1080×2340 at 400 dpi) | every new control is measured | width and height ≥ 48 dp; attack button ≥ 72 dp |
| AC-16 | the reference device | every new control is measured | ≥ 30 dp from every safe-area edge, and ≥ 8 dp from its neighbour |
| AC-17 | 300 frames with all controls tapped repeatedly | GC alloc is sampled | `0 B` per frame |
| AC-18 | a card modal is open | a new control beneath it is tapped | no event is raised |
| AC-19 | `Bootstrap.unity` built by `Shaiya/Build Scaffold Assets` | the `StatusHud` prefab is inspected | `TargetFrame`, `MinimapFrame` and the 6 menu buttons exist and are wired on `StatusHud`; every menu button is ≥ 48 dp with ≥ 8 dp to its neighbours |
| AC-20 | the reference device in portrait | the potion bar lays itself out | it uses its portrait positions, and every potion button is ≥ 8 dp from the joystick area, the wheel and the utility bar and ≥ 30 dp from the safe-area edges |
| AC-21 | `AutoAttackEnabled == true` | the joystick publishes `MoveInput == Vector2.zero` (touch inside the dead zone, or release) | `AutoAttackEnabled` is still `true` and no `AutoAttackToggled` is raised (v1.2) |

---

## 11. Edge Cases

| ID | Case | Expected |
| --- | --- | --- |
| EC-01 | Two quick taps on the page badge | page advances twice; label equals page after each tap |
| EC-02 | Slot tapped while its overlay is cooling down | event still published; cooldown policy belongs to T00006 |
| EC-03 | Pointer released outside a button | no event (existing `Button` behaviour, kept) |
| EC-04 | `MobileInputManager.Instance == null` | no exception; nothing raised (existing null-guard pattern) |
| EC-05 | Left-handed mirror toggled at runtime | slots, Auto, badge, utility bar and potion bar all relocate in one `ApplyArcLayout()` call |
| EC-06 | Screen narrower than the cluster (portrait 1080×1920) | controls remain inside the safe area and ≥ 30 dp from its edges, per the existing portrait-clearance rule |
| EC-07 | App backgrounded while `AUTO` is on | state is kept; the combat layer decides (T00006) |
| EC-08 | No target selected, no map data (v1.1) | target frame and minimap show their builder placeholder text; nothing throws |
| EC-09 | `AUTO` tapped on while the joystick is already held outside its dead zone (v1.2) | the next non-zero `MoveInput` cancels it: moving always wins (A-06) |

---

## 12. Testing Strategy

| What | Test | Covers |
| --- | --- | --- |
| Dual-arc geometry | extend `Assets/Tests/EditMode/Input/CombatActionWheelArcTests.cs` | AC-01, AC-02, AC-03, SC-02 |
| Page cycle, slot locality, bounds | extend `Assets/Tests/EditMode/Input/CombatActionWheelTests.cs` | AC-04, AC-05, AC-06 |
| Per-page cooldown | extend `Assets/Tests/EditMode/Input/CombatActionWheelCooldownTests.cs` | AC-07, AC-08, SC-04 |
| Auto toggle and cancel-on-move | extend `CombatActionWheelTests.cs` (state and event) and `TouchFlowTests.cs` (highlight in the scene) | AC-09, AC-10, AC-21, EC-09 |
| Utility and potion events, prefab wiring, mirror, portrait layout | new `Assets/Tests/EditMode/UI/HudShortcutTests.cs` | AC-11, AC-12, AC-13, AC-20, EC-05 |
| Top HUD layout | new `Assets/Tests/EditMode/UI/StatusHudTopLayoutTests.cs`; existing `Assets/Tests/PlayMode/UI/CardTouchTargetTests.cs` | AC-19 |
| HUD level label | new `Assets/Tests/EditMode/UI/StatusHudPortraitTests.cs` | AC-14 |
| Touch size, clearance, spacing (landscape and portrait, across groups) | extend `Assets/Tests/PlayMode/Input/TouchTargetTests.cs` | AC-15, AC-16, AC-20, EC-05, EC-06 |
| No per-frame allocation | re-run `InputAllocationTests.cs` with new controls in the scene | AC-17 |
| Modal blocking | extend `Assets/Tests/PlayMode/Input/TouchFlowTests.cs` | AC-18 |

**Manual:** MT-01 enter Play Mode, cycle all 3 pages, toggle `AUTO`, tap each utility and potion button and read the published events in the console; MT-02 repeat with `MirrorForLeftHand` on; MT-03 repeat in portrait.

---

## 13. Security Considerations

- **Authentication / authorization:** N/A — no accounts or roles in the client.
- **Validation:** slot index `0`–`8`, page `0`–`2`, quick slot `0`–`7`, fill `0`–`1`; anything else is rejected and logged.
- **Data protection:** none stored; none sent.
- **API security:** N/A — no endpoint. Auto-attack and shortcuts are intents only; the server remains authoritative when T00005 connects.

---

## 14. Implementation Notes

- **Conventions:** namespaces `ShaiyaMobile.Input` / `ShaiyaMobile.UI.Hud`; XML docs on every public member; nullable annotations in `UI` as the existing files use them.
- **Do not change:** `Assets/Scripts/Data/**`, `Assets/Scripts/UI/Cards/**`, `Assets/Scripts/Core/**`, `VirtualJoystick.cs`, `SafeAreaAdapter.cs`.
- **Pitfalls:**
  - `SlotCount` is baked into serialized arrays (`m_SlotButtons`, `m_CooldownOverlays`); the builders must regenerate the prefab or Unity keeps 6-element arrays.
  - `ComputeSlotPosition` has existing tests: keep it; add the dual-arc function beside it.
  - Slot labels and the badge use `TMP_Text.SetCharArray` with cached buffers (see `ResourceBar.cs:10-15`).
  - `context.md` v1 cites `CombatActionWheelTests.cs` as PlayMode; it is EditMode (`Assets/Tests/EditMode/Input/`).
- **Config / deploy:** none; no `bundleVersion` change until the ticket ships, then per [versioning.md](../../../rules/conditional/versioning.md).
- **Rollback:** revert the branch; no data migration.
- **Review findings:**
  - verify v1 #1 — each utility button publishes the `UtilityAction` its caption names; the prefab's button order follows the enum → fixed 2026-10-31
  - verify v1 #4 — every top-menu and card button stays ≥ 48 dp with ≥ 8 dp between neighbours → fixed 2026-10-31
  - verify v1 #5 — the shipped prefab carries the §8 radii (200 / 340); every control (wheel, utility bar, potion bar) stays ≥ 30 dp from each safe-area edge and ≥ 8 dp from every other control → fixed 2026-10-31
  - verify v1 #6 — in portrait the wheel keeps ≥ 24 dp from the joystick and the potion bar moves above the thumb controls → fixed 2026-10-31
  - verify v1 #7 — `MirrorForLeftHand` relocates the utility bar in the same `ApplyArcLayout()` call (via `MobileInputManager.HandednessChanged`) → fixed 2026-10-31
  - verify v1 #8 — no rendering-quality or package changes ride on this ticket → fixed 2026-10-31
  - investigation v1 (AC-17) — the page badge assigns cached per-page strings through `TMP_Text.text`, never `SetCharArray` (which allocates a char[] and a string per call in the Editor); this supersedes the Pitfalls note for the badge → fixed 2026-10-31
  - design-review v1 #1 — in portrait the top HUD uses its portrait poses: target frame under the player frame, menu under the minimap; nothing overlaps the resource bars or leaves a 1080-unit canvas → fixed 2026-10-31
  - design-review v1 #2 — in landscape the target frame is 170 dp wide and top-centred, clear of the player frame and the menu on a 1920-unit (16:9) canvas → fixed 2026-10-31
  - design-review v1 #3 — every label meets 4.5:1 on its own fill: the AUTO caption turns near-black while Auto is on; the compass uses `CardPalette.CompassNorth` → fixed 2026-10-31
  - design-review v1 #4 — HUD text never sits directly on the 3D scene: target frame and minimap labels have a `CardPalette.SurfaceCard` plate → fixed 2026-10-31
  - design-review v1 #5 — every HUD label is ≥ 12 dp on the worst-case device → fixed 2026-10-31
  - investigation v2 — every colour that carries a white label is registered in `CardPalette.LabelBearingSurfaces` and clears 4.5:1 opaque; the target portrait (`TargetAccent`) is (0.80, 0.22, 0.22), 5.01:1 → fixed 2026-10-31

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | 9 slots per page (4 inner + 5 outer) × 3 pages | one constant and prefab regeneration | Confirmed — product owner, 2026-10-31 (verify v1 Finding #2) |
| ~~A-02~~ | ~~The input layer never clears Auto-Attack on joystick movement; T00006 decides cancel-on-move~~ | — | Retired v1.2: product owner, 2026-10-31 — moving the joystick cancels Auto-Attack (FR-04) |
| A-06 | Auto-Attack enabled while the joystick is already held is cancelled on the next non-zero `MoveInput` (moving always wins) | cancel only on a new drag start instead: one condition in `SetMoveInput` | Unconfirmed — follows from the product owner's rule; no special case requested |
| A-03 | Radii 200 / 340 and steps 40° / 28° give ≥ 8 dp gaps at 1920×1080 (30° inner was geometrically impossible; corrected by verify v1. The outer step is 28°, as §8 and the shipped default have always had it; A-03's 25° was left behind by that correction and is corrected by verify v5) | two serialized fields | Unconfirmed — checked by AC-16 |
| A-04 | 8 potion quick slots in a 2 × 4 grid | one constant | Confirmed — product owner, 2026-10-31 (verify v1 Finding #2) |
| A-05 | The EXP bar waits for T00005 data | none now | Confirmed — `IPlayerStateProvider.cs:106-121` has no experience member |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Extend `CombatActionWheel` and `MobileInputManager` | a second wheel component | keeps T00002 tests and the façade (T00002 D-03) |
| D-02 | `ActionSlot` stays page-local; consumers add `page * CombatActionWheel.SlotCount` | raise a global index | no signature break; `SkillPageChanged` carries the page |
| D-03 | Utility and potion widgets live in `UI/Hud`, the enum in `Input` | everything in `Input` | `UI.asmdef` already references `Input`; the reverse would be a cycle |
| D-04 | Cooldowns stored per (page, slot) in the wheel | one overlay set cleared on page change | a cooling skill on page 2 must stay correct while page 1 is shown |
| D-05 | Auto state lives in `MobileInputManager` | in the wheel | consumers must not depend on the widget (T00002 D-03) |
| D-06 | Handedness reaches the utility bar through `MobileInputManager.HandednessChanged` | the wheel referencing `SideUtilityBar` | `Input` cannot reference `UI` (D-03) |
| D-07 | Top HUD built as placeholders now, bound to data later | wait for T00005 / T00006 | product owner's reference layout (2026-10-31); placeholders keep the layout stable |
| D-08 | The cancel-on-move lives in `MobileInputManager.SetMoveInput`; the wheel follows `AutoAttackToggled` for its highlight | `VirtualJoystick` clearing Auto; the wheel polling the state | the manager owns the Auto state (D-05) and already receives every move; the joystick stays unaware of combat (T00002 D-03); an event keeps the highlight right without per-frame work (NFR-02) |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| ~~Q-01~~ | ~~Confirm 8 slots per page (A-01), or give another split~~ | Product owner | Resolved 2026-10-31: 4 inner + 5 outer (A-01) |
| ~~Q-02~~ | ~~Should moving the joystick cancel Auto-Attack (A-02)?~~ | Product owner | Resolved 2026-10-31: yes — moving cancels Auto-Attack (FR-04 v1.2) |

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-10-27 | Initial | Created specification | — | All |
| 1.0 | 2026-10-31 | Minor | Inner-arc default step 30° → 40° | Spec error found by verify run v1 (Case 1): 30° at radius 200 makes AC-16 impossible | §8 Layout defaults, §15 A-03 |
| 1.0 | 2026-10-31 | Minor | Review findings recorded — /webkit-fix R00001 --verify (run v1): #1, #4–#8 | — | §14 |
| 1.1 | 2026-10-31 | Major | 9 skill slots (4 + 5), 8 potion slots (2 × 4) with a portrait layout, top HUD placeholders (target frame, minimap, top-right menu), handedness event | Product owner changed the requirement (verify v1 Findings #2, #3, Case 2); impact: slot and quick-slot ranges, D-02 consumer formula, new FR-09, AC-19, AC-20, EC-08 | Metadata, §1, §2, §4, §5, §6 (FR-01, FR-02, FR-06, FR-09), §8, §10 (AC-02, AC-06, AC-08, AC-19, AC-20), §11, §12, §13, §15 |
| 1.1 | 2026-10-31 | Minor | Review findings recorded — /webkit-fix R00001 --investigation (run v1): page badge label allocation (AC-17) | — | §14 |
| 1.1 | 2026-10-31 | Minor | Review findings recorded — /webkit-fix R00001 --design-review (run v1): #1–#5 | — | §14 |
| 1.1 | 2026-10-31 | Minor | Review findings recorded — /webkit-fix R00001 --investigation (run v2): target level label contrast | — | §14 |
| 1.2 | 2026-10-31 | Major | Moving the joystick cancels Auto-Attack; the AUTO highlight follows `AutoAttackToggled` | Product owner answered Q-02 (2026-10-31); impact: FR-04 behaviour reversed, AC-10 reversed, new AC-21 / EC-09 / A-06 / D-08, A-02 retired | §4, §5 Flow 3, §6 FR-04, §8, §10 (AC-10, AC-21), §11 (EC-09), §12, §15 (A-02, A-06, D-08, Q-02) |
| 1.2 | 2026-10-31 | Minor | Status Draft → Approved by the product owner; no open questions remain (Q-01, Q-02 resolved) | — | Metadata |
| 1.2 | 2026-10-31 | Minor | Status Approved → Done: ticket closed by verify v4 (✅ PASS, reviews approved, 20/20 tasks, no open questions) | — | Metadata |
| 1.2 | 2026-11-08 | Minor | A-03's outer-arc step 25° → 28° | Spec error found by verify run v5 (Case 1): A-03 contradicted §8 Layout defaults and the shipped default (`CombatActionWheel.cs:117`), both 28°; the verify v1 inner-step correction updated §8 but left A-03's outer figure behind | §15 A-03 |
