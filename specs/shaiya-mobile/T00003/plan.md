# Implementation Plan — Mobile Card UI System

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00003 |
| Feature Name | Mobile Card UI System |
| Specification | `.agents/specs/shaiya-mobile/T00003/spec.md` |
| Based on Spec Version | 1.1 |
| Plan Revision | 3 |
| Created Date | 2026-10-25 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | shaiya-mobile — Unity project root is `shaiya-mobile/` (git remote `ZentreLinkCore/shaiya-mobile`) |
| Backend | N/A — no server-side component; live state arrives through T00005 |
| Frontend | Unity 6 LTS, C#, URP, UGUI; scripts under `Assets/Scripts/UI/`, `.cs` |
| HTTP client | N/A — no network layer in this ticket (D-01 isolates it behind `IPlayerStateProvider`) |
| State | `IPlayerStateProvider` (`Assets/Scripts/UI/State/`), with `MockPlayerStateProvider` for development and tests |
| Database conventions | Read-only SQLite via `GameDatabase` (T00001). Items use a **composite key** `(byte type, byte typeId)`, never a single id |
| Design system | `Assets/Prefabs/UI/` and `Assets/UI/Atlases/UI-Cards.spriteatlas` — extended from T00002's `HUDCanvas.prefab` |
| Reference implementation | `Assets/Scripts/UI/SafeAreaAdapter.cs` and `Assets/Prefabs/UI/HUDCanvas.prefab` (T00002) |
| Checks | Unity Editor console: 0 errors, 0 warnings from project scripts |
| Tests | Unity Test Framework — `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` and `-testPlatform PlayMode`. The runner and both test assemblies are created by T00002 TASK-03 |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| `GameDatabase` item lookup | T00001 `spec.md:47` — `GetItem(byte type, byte typeId)` | `Assets/Scripts/Data/GameDatabase.cs` (T00001, pending) | REUSE — the only item lookup; never duplicate it |
| `item_defs` / `product_defs` tables | T00001 `spec.md:43,46` | Defined by T00001 FR-01 and FR-04 | REUSE — no new table |
| Safe-area canvas | T00002 `plan.md` TASK-12 | `Assets/Prefabs/UI/HUDCanvas.prefab` | EXTEND — cards and HUD parent into its safe-area panel |
| `UI.asmdef` | T00002 `plan.md` TASK-06 | `Assets/Scripts/UI/UI.asmdef` | EXTEND — add the Cards, Hud, Components and State folders |
| Input blocking | T00002 `spec.md` FR-05 — `MobileInputManager.IsPointerBlocked()` | `Assets/Scripts/Input/MobileInputManager.cs` | REUSE — cards rely on it for AC-04 |
| Card modal controller | context.md v1.0 — `Test-Path Assets/Scripts/UI` → False | NONE | CREATE — no modal manager exists |
| Recycling grid | context.md v1.0 — `Test-Path Assets/Scripts/UI` → False; Unity `ScrollRect` renders all children | NONE | CREATE — `ScrollRect` alone does not recycle cells (D-02) |
| Item slot component | context.md v1.0 — `Test-Path Assets/Scripts/UI` → False | NONE | CREATE |
| Resource bar | context.md v1.0 — `Test-Path Assets/Scripts/UI` → False | NONE | CREATE |
| Desktop window layout | `Shaiya Core Client/CONFIG.INI:116-168` | 7 sheets + 12 HUD elements, absolute pixel anchors per resolution | CREATE — the layout is resolution-keyed and cannot be reused; it serves as the element inventory only |
| Item icon artwork | `find . -maxdepth 4 -iname '*.dds'` → no match; packed in `data.saf` | NONE | CREATE placeholder — real extraction is unassigned (Q-03, D-05) |

---

## 3. File Change Map

All paths are relative to the Unity project root `shaiya-mobile/`.

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `Assets/Scripts/UI/UI.asmdef` | Modify | TASK-01 | NFR-04 |
| 2 | `Assets/UI/Atlases/UI-Cards.spriteatlas` | Create | TASK-02 | NFR-02 |
| 3 | `Assets/Scripts/UI/State/IPlayerStateProvider.cs` | Create | TASK-03 | FR-06 |
| 4 | `Assets/Scripts/UI/State/MockPlayerStateProvider.cs` | Create | TASK-04 | FR-06 |
| 5 | `Assets/Scripts/UI/Hud/ResourceBar.cs` | Create | TASK-05 | FR-05 |
| 6 | `Assets/Scripts/UI/Hud/StatusHud.cs` | Create | TASK-06 | FR-05 |
| 7 | `Assets/Scripts/UI/Components/ItemSlot.cs` | Create | TASK-07 | FR-02, FR-03 |
| 8 | `Assets/Scripts/UI/Components/VirtualizedGrid.cs` | Create | TASK-08 | FR-02 |
| 9 | `Assets/Scripts/UI/Cards/CardModalController.cs` | Create | TASK-09 | FR-01 |
| 10 | `Assets/Scripts/UI/Cards/InventoryCard.cs` | Create | TASK-10 | FR-02 |
| 11 | `Assets/Scripts/UI/Cards/CharacterSheetCard.cs` | Create | TASK-11 | FR-03 |
| 12 | `Assets/Scripts/UI/Cards/ItemMallCard.cs` | Create | TASK-12 | FR-04 |
| 13 | `Assets/Prefabs/UI/Components/ItemSlot.prefab` | Create | TASK-13 | FR-02 |
| 14 | `Assets/Prefabs/UI/Hud/StatusHud.prefab` | Create | TASK-14 | FR-05 |
| 15 | `Assets/Prefabs/UI/Cards/InventoryCard.prefab` | Create | TASK-15 | FR-02 |
| 16 | `Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` | Create | TASK-16 | FR-03 |
| 17 | `Assets/Prefabs/UI/Cards/ItemMallCard.prefab` | Create | TASK-17 | FR-04 |
| 18 | `Assets/Prefabs/UI/HUDCanvas.prefab` | Modify | TASK-18 | FR-01, FR-05 |
| 19 | `Assets/Tests/EditMode/UI/ResourceBarTests.cs` | Create | TASK-05 | AC-15, AC-16, AC-17 |
| 20 | `Assets/Tests/EditMode/UI/ItemSlotTests.cs` | Create | TASK-07 | AC-08, AC-09 |
| 21 | `Assets/Tests/EditMode/UI/VirtualizedGridTests.cs` | Create | TASK-08 | AC-05, AC-06 |
| 22 | `Assets/Tests/EditMode/UI/CardModalControllerTests.cs` | Create | TASK-09 | AC-01, AC-02, AC-03 |
| 23 | `Assets/Tests/EditMode/UI/ItemMallCardTests.cs` | Create | TASK-12 | AC-12, AC-14 |
| 24 | `Assets/Tests/PlayMode/UI/InventoryScrollTests.cs` | Create | TASK-19 | AC-06, AC-21 |
| 25 | `Assets/Tests/PlayMode/UI/CardStackTests.cs` | Create | TASK-20 | AC-03, AC-04 |
| 26 | `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` | Create | TASK-21 | AC-18, AC-20 |
| 27 | `Assets/Tests/PlayMode/UI/ItemMallPagingTests.cs` | Create | TASK-22 | AC-13 |
| 28 | `Assets/Tests/PlayMode/UI/CardSafeAreaTests.cs` | Create | TASK-23 | AC-22 |
| 29 | `Assets/Tests/PlayMode/UI/CardTouchTargetTests.cs` | Create | TASK-24 | AC-23 |
| 30 | `CHANGELOG.md` | Modify | TASK-25 | NFR-04 |

---

## 4. Phase 1 — Preparation

- **Goal:** The UI assembly covers the new folders and the sprite atlas exists.
- **Exit check:** The project compiles with 0 errors and the atlas is present in the build.

- [x] **TASK-01 — Extend the UI assembly definition**
  - **Files:** `Assets/Scripts/UI/UI.asmdef` (Modify)
  - **Change:** Confirm the assembly's scope covers `Cards/`, `Hud/`, `Components/` and `State/` subfolders. Add a reference to the `Data` assembly if T00001 placed `GameDatabase` in one; otherwise rely on the default assembly. Do not move or edit any file under `Assets/Scripts/Data/`.
  - **Test:** None — an assembly definition change has no behavior; proven by the phase exit check.
  - **Covers:** NFR-04
  - **Depends on:** None (requires T00002 TASK-06 to have landed)
  - **Done when:** The project compiles with 0 errors and `UI` resolves `GameDatabase`.

- [x] **TASK-02 — Create the UI sprite atlas**
  - **Files:** `Assets/UI/Atlases/UI-Cards.spriteatlas` (Create)
  - **Change:** Create a sprite atlas including the card, slot and bar sprites, with ASTC compression for Android and iOS. Include the item-icon placeholder sprite.
  - **Test:** None — an atlas asset has no behavior; its draw-call effect is observed in TASK-19.
  - **Covers:** NFR-02
  - **Depends on:** None
  - **Done when:** The atlas packs without errors and the placeholder sprite resolves from it.

---

## 5. Phase 2 — Backend

- **Goal:** N/A — no server-side component. The state boundary and the presentation-logic components are built here because the cards depend on them.
- **Exit check:** All EditMode tests for the provider, bar, slot and grid are green.

- [x] **TASK-03 — Define IPlayerStateProvider**
  - **Files:** `Assets/Scripts/UI/State/IPlayerStateProvider.cs` (Create)
  - **Change:** Interface exposing `IReadOnlyList<InventorySlotState> Bag`, `IReadOnlyList<InventorySlotState> Equipment`, `PlayerResources Resources` (current and max for HP, MP, SP) and `event Action StateChanged`. Declare `InventorySlotState` as a readonly struct carrying `byte Type`, `byte TypeId`, `int Count`. No type in this file references a network or SQLite type.
  - **Test:** None — an interface has no behavior; its contract is exercised by TASK-04 onward.
  - **Covers:** FR-06
  - **Depends on:** TASK-01
  - **Done when:** The interface compiles and no card file references a network type.

- [x] **TASK-04 — Implement MockPlayerStateProvider**
  - **Files:** `Assets/Scripts/UI/State/MockPlayerStateProvider.cs` (Create)
  - **Change:** Fixture implementation with a configurable bag (default 200 slots), 8 equipment slots with 3 filled, and resources HP 450/900, MP 300/600, SP 120/400. Expose setters that raise `StateChanged` so tests can drive updates.
  - **Test:** Covered by `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` (TASK-21), which drives it and asserts propagation.
  - **Covers:** FR-06, AC-19
  - **Depends on:** TASK-03
  - **Done when:** The mock compiles and raises `StateChanged` when a setter is called.

- [x] **TASK-05 — Implement ResourceBar**
  - **Files:** `Assets/Scripts/UI/Hud/ResourceBar.cs` (Create), `Assets/Tests/EditMode/UI/ResourceBarTests.cs` (Create)
  - **Change:** Component with `static float ComputeFill(int current, int max)` returning `0.0` when `max <= 0`, clamping to `0.0`–`1.0` otherwise. `SetValues(int current, int max)` sets the fill image and rebuilds the label into a **cached** `StringBuilder` field — no string interpolation, no concatenation.
  - **Test:** `Assets/Tests/EditMode/UI/ResourceBarTests.cs` — asserts 450/900 → 0.5; 0/0 → 0.0; 1000/900 → 1.0; negative current → 0.0.
  - **Covers:** FR-05, AC-15, AC-16, AC-17
  - **Depends on:** TASK-01
  - **Done when:** `ResourceBarTests` passes in the EditMode suite.

- [x] **TASK-06 — Implement StatusHud**
  - **Files:** `Assets/Scripts/UI/Hud/StatusHud.cs` (Create)
  - **Change:** Holds three `ResourceBar` references (HP, MP, SP), subscribes to `IPlayerStateProvider.StateChanged`, and pushes values on change only — not every frame. Unsubscribes in `OnDestroy`.
  - **Test:** Covered by `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` (TASK-21) — the component has no logic independent of its bars and provider.
  - **Covers:** FR-05, AC-20
  - **Depends on:** TASK-04, TASK-05
  - **Done when:** The component compiles and updates all three bars when the provider raises `StateChanged`.

- [x] **TASK-07 — Implement ItemSlot**
  - **Files:** `Assets/Scripts/UI/Components/ItemSlot.cs` (Create), `Assets/Tests/EditMode/UI/ItemSlotTests.cs` (Create)
  - **Change:** `Bind(InventorySlotState state)` resolves the definition through `GameDatabase.GetItem(state.Type, state.TypeId)` and renders icon, stack count and rarity frame. An unresolved pair renders the placeholder sprite and the label `Unknown item (type, typeId)` without throwing. An empty slot renders the empty-slot sprite. Raises `SlotSelected(int slotIndex)` on tap.
  - **Test:** `Assets/Tests/EditMode/UI/ItemSlotTests.cs` — asserts a known item binds its name and icon; `(99, 99)` renders the placeholder and the exact label; an empty slot renders the empty sprite; stack counts 1 and 99 render correctly.
  - **Covers:** FR-02, FR-03, AC-08, AC-09
  - **Depends on:** TASK-03
  - **Done when:** `ItemSlotTests` passes, including the unresolved-key case with no exception.

- [x] **TASK-08 — Implement VirtualizedGrid**
  - **Files:** `Assets/Scripts/UI/Components/VirtualizedGrid.cs` (Create), `Assets/Tests/EditMode/UI/VirtualizedGridTests.cs` (Create)
  - **Change:** `static (int firstIndex, int count) ComputeVisibleWindow(float scrollOffset, float rowHeight, int visibleRows, int itemCount)` as a pure method. The component instantiates at most `visibleRows + 2` rows of cells once, then rebinds cells whose index changed on scroll. No `Instantiate` or `Destroy` after the initial pool fill.
  - **Test:** `Assets/Tests/EditMode/UI/VirtualizedGridTests.cs` — asserts the window for 0 items, fewer items than visible rows, and 200 items at top, middle and end offsets; asserts the instantiated cell count never exceeds `visibleRows + 2`.
  - **Covers:** FR-02, AC-05, AC-06, NFR-03
  - **Depends on:** TASK-07
  - **Done when:** `VirtualizedGridTests` passes, including the cell-count bound at 200 items.

- [x] **TASK-09 — Implement CardModalController**
  - **Files:** `Assets/Scripts/UI/Cards/CardModalController.cs` (Create), `Assets/Tests/EditMode/UI/CardModalControllerTests.cs` (Create)
  - **Change:** `Open(string cardId)` pushes a registered card and starts a 200 ms slide-in using a cached `WaitForSeconds`; a duplicate open is ignored; an unregistered id is rejected with a warning and no push. `Close()` pops the topmost card only and is a no-op on an empty stack. The card root uses a `GraphicRaycaster` and a full-screen blocker so touches do not reach gameplay.
  - **Test:** `Assets/Tests/EditMode/UI/CardModalControllerTests.cs` — asserts open pushes; duplicate open leaves depth at 1; close pops exactly one; close on an empty stack is a no-op; unregistered id is rejected.
  - **Covers:** FR-01, AC-01, AC-02, AC-03
  - **Depends on:** TASK-01
  - **Done when:** `CardModalControllerTests` passes in the EditMode suite.

- [x] **TASK-10 — Implement InventoryCard**
  - **Files:** `Assets/Scripts/UI/Cards/InventoryCard.cs` (Create)
  - **Change:** Binds `IPlayerStateProvider.Bag` to `VirtualizedGrid`, shows the "No items" empty state at count 0, and renders the selected item's detail (`Attack`, `Defense`, `Resist`, `Weight`, `ReqLevel`) in the detail area on `SlotSelected`.
  - **Test:** Covered by `Assets/Tests/PlayMode/UI/InventoryScrollTests.cs` (TASK-19); the card's own logic is binding and delegation, exercised end to end there.
  - **Covers:** FR-02, AC-07
  - **Depends on:** TASK-08, TASK-09, TASK-04
  - **Done when:** The card compiles, shows the empty state at 0 items, and shows detail on slot selection.

- [x] **TASK-11 — Implement CharacterSheetCard**
  - **Files:** `Assets/Scripts/UI/Cards/CharacterSheetCard.cs` (Create)
  - **Change:** Renders one `ItemSlot` per equipment position from `IPlayerStateProvider.Equipment`, with a silhouette placeholder for empty positions, plus level and enchant values rendered unclamped up to `LevelCap` 80 and `EnchantCap` 20. Shows item detail on `SlotSelected`.
  - **Test:** Covered by `Assets/Tests/PlayMode/UI/CardStackTests.cs` (TASK-20), which opens this card and asserts filled and empty slot rendering.
  - **Covers:** FR-03, AC-09, AC-10, AC-11
  - **Depends on:** TASK-07, TASK-09, TASK-04
  - **Done when:** The card renders 3 filled and 5 empty slots from the mock, and level 80 / enchant 20 render unclamped.

- [x] **TASK-12 — Implement ItemMallCard**
  - **Files:** `Assets/Scripts/UI/Cards/ItemMallCard.cs` (Create), `Assets/Tests/EditMode/UI/ItemMallCardTests.cs` (Create)
  - **Change:** `static int BuildPageCount(int productCount, int perPage)` as a pure method. Reads `product_defs` through `GameDatabase`, resolving each row's `ItemType` + `ItemTypeID` to a name through the same composite-key lookup; renders 6 tiles per page with name, `ItemCount` and `BuyCost`; recycles tiles on paging; clamps an out-of-range page request; shows "Item Mall unavailable" on an empty or failed read. Performs no purchase.
  - **Test:** `Assets/Tests/EditMode/UI/ItemMallCardTests.cs` — asserts 30 rows at 6 per page → 5 pages; 0 rows → empty state; 7 rows → 2 pages; an out-of-range page index clamps.
  - **Covers:** FR-04, AC-12, AC-14
  - **Depends on:** TASK-09, TASK-07
  - **Done when:** `ItemMallCardTests` passes in the EditMode suite.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** Prefabs and the canvas wire the components into usable cards inside the safe area.
- **Exit check:** Every card opens and closes in Play Mode inside the safe area with the HUD visible.

- [x] **TASK-13 — Build the ItemSlot prefab**
  - **Files:** `Assets/Prefabs/UI/Components/ItemSlot.prefab` (Create)
  - **Change:** Icon image, stack-count label, rarity frame and selection highlight, with `ItemSlot` attached. Interactive rect ≥ 48 × 48 dp with ≥ 8 dp margin; sprites sourced from `UI-Cards.spriteatlas`.
  - **Test:** Covered by `Assets/Tests/PlayMode/UI/CardTouchTargetTests.cs` (TASK-24).
  - **Covers:** FR-02
  - **Depends on:** TASK-07, TASK-02
  - **Done when:** The prefab instantiates and binds a fixture slot correctly.

- [x] **TASK-14 — Build the StatusHud prefab**
  - **Files:** `Assets/Prefabs/UI/Hud/StatusHud.prefab` (Create)
  - **Change:** Three `ResourceBar` instances (HP, MP, SP) plus the inventory, character and Item Mall open-buttons, anchored inside the safe-area panel, each button ≥ 48 × 48 dp.
  - **Test:** Covered by `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` (TASK-21) and `CardTouchTargetTests.cs` (TASK-24).
  - **Covers:** FR-05
  - **Depends on:** TASK-06, TASK-02
  - **Done when:** The prefab shows all three bars and its buttons open the matching cards.

- [x] **TASK-15 — Build the InventoryCard prefab**
  - **Files:** `Assets/Prefabs/UI/Cards/InventoryCard.prefab` (Create)
  - **Change:** Card shell with a title, close button, scroll viewport hosting `VirtualizedGrid`, a detail area and an empty-state label, with `InventoryCard` attached. Card fits inside the safe-area panel at 400 px width.
  - **Test:** Covered by `Assets/Tests/PlayMode/UI/InventoryScrollTests.cs` (TASK-19).
  - **Covers:** FR-02
  - **Depends on:** TASK-10, TASK-13
  - **Done when:** The card opens in Play Mode and scrolls a 200-item fixture bag.

- [x] **TASK-16 — Build the CharacterSheetCard prefab**
  - **Files:** `Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` (Create)
  - **Change:** Equipment slot layout (8 positions), stat rows for level, enchant and the six requirement stats, a detail area and a close button, with `CharacterSheetCard` attached.
  - **Test:** Covered by `Assets/Tests/PlayMode/UI/CardStackTests.cs` (TASK-20).
  - **Covers:** FR-03
  - **Depends on:** TASK-11, TASK-13
  - **Done when:** The card opens showing 3 filled and 5 empty equipment slots.

- [x] **TASK-17 — Build the ItemMallCard prefab**
  - **Files:** `Assets/Prefabs/UI/Cards/ItemMallCard.prefab` (Create)
  - **Change:** Horizontal paged scroll area with 6 tile positions, a page indicator, a detail area, an unavailable-state label and a close button, with `ItemMallCard` attached.
  - **Test:** Covered by `Assets/Tests/PlayMode/UI/ItemMallPagingTests.cs` (TASK-22).
  - **Covers:** FR-04
  - **Depends on:** TASK-12, TASK-13
  - **Done when:** The card opens, shows page 1 of a 30-product fixture, and swipes to page 2.

- [x] **TASK-18 — Wire the cards and HUD into HUDCanvas**
  - **Files:** `Assets/Prefabs/UI/HUDCanvas.prefab` (Modify)
  - **Change:** Add a `CardLayer` child (above the HUD, carrying `CardModalController` and the three card prefabs, inactive by default) and the `StatusHud` prefab instance, both parented into T00002's safe-area panel. The HUD sits **outside** the card layer's `CanvasGroup` so it stays visible when a card opens (D-04). Do not modify the `CanvasScaler` values or `SafeAreaAdapter` from T00002.
  - **Test:** Covered by `Assets/Tests/PlayMode/UI/CardStackTests.cs` (TASK-20) and `CardSafeAreaTests.cs` (TASK-23).
  - **Covers:** FR-01, FR-05
  - **Depends on:** TASK-14, TASK-15, TASK-16, TASK-17
  - **Done when:** All three cards open and close from the HUD buttons and the HUD stays visible behind an open card.

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised (§8) and the project's checks pass. The per-task EditMode tests already exist; this phase adds the PlayMode tests that span components.
- **Exit check:** Both suites green; AC walk in §8 complete; MT-01 to MT-03 run.

- [x] **TASK-19 — PlayMode inventory scroll and performance test**
  - **Files:** `Assets/Tests/PlayMode/UI/InventoryScrollTests.cs` (Create)
  - **Change:** Open the inventory card with a 200-item mock bag; scroll to the end and back; assert the instantiated cell count never exceeds `visibleRows + 2`, every visible cell shows the item at its index, and the frame rate stays ≥ 55 FPS over 5 seconds of continuous scrolling. Assert the empty-bag case renders "No items".
  - **Covers:** AC-06, AC-07, AC-21, SC-01, SC-02
  - **Depends on:** TASK-18
  - **Done when:** All `InventoryScrollTests` pass in the PlayMode suite.

- [x] **TASK-20 — PlayMode card stack and input blocking test**
  - **Files:** `Assets/Tests/PlayMode/UI/CardStackTests.cs` (Create)
  - **Change:** Open Inventory then Character (depth 2); assert `Close()` removes only the character card; assert a touch on the gameplay area behind an open card leaves `MobileInputManager.MoveInput` at `Vector2.zero`; assert the character card shows 3 filled and 5 empty slots and renders level 80 / enchant 20.
  - **Covers:** AC-03, AC-04, AC-09, AC-10, AC-11
  - **Depends on:** TASK-18
  - **Done when:** All `CardStackTests` pass in the PlayMode suite.

- [x] **TASK-21 — PlayMode HUD allocation test**
  - **Files:** `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` (Create)
  - **Change:** Drive `MockPlayerStateProvider` to change HP, MP and SP every frame for 300 frames under `Unity.Profiling.Recorder`; assert 0 B GC allocation attributable to HUD updates and that each bar reflects the new values within 1 frame.
  - **Covers:** AC-18, AC-19, AC-20, SC-03
  - **Depends on:** TASK-18
  - **Done when:** All `HudAllocationTests` pass with 0 B recorded.

- [x] **TASK-22 — PlayMode Item Mall paging test**
  - **Files:** `Assets/Tests/PlayMode/UI/ItemMallPagingTests.cs` (Create)
  - **Change:** Open the Item Mall with 30 fixture products; assert page 1 shows 6 tiles with resolved name, `ItemCount` and `BuyCost`, the indicator reads 1 of 5, a swipe advances to page 2, and no additional tiles are instantiated on paging.
  - **Covers:** AC-12, AC-13
  - **Depends on:** TASK-18
  - **Done when:** All `ItemMallPagingTests` pass in the PlayMode suite.

- [x] **TASK-23 — PlayMode card safe-area test**
  - **Files:** `Assets/Tests/PlayMode/UI/CardSafeAreaTests.cs` (Create)
  - **Change:** Inject a safe-area rect with a 100 px top inset and a bottom home bar; open each card and the HUD in turn; assert no UI rect falls outside `Screen.safeArea` in portrait and landscape.
  - **Covers:** AC-22, SC-05
  - **Depends on:** TASK-18
  - **Done when:** All `CardSafeAreaTests` pass in the PlayMode suite.

- [x] **TASK-24 — PlayMode card touch target audit**
  - **Files:** `Assets/Tests/PlayMode/UI/CardTouchTargetTests.cs` (Create)
  - **Change:** Enumerate every interactive rect across the three cards and the HUD, convert to dp using `Screen.dpi`, and assert each is ≥ 48 × 48 dp with ≥ 8 dp margin between neighbours.
  - **Covers:** AC-23, SC-04
  - **Depends on:** TASK-18
  - **Done when:** All `CardTouchTargetTests` pass in the PlayMode suite.

- [x] **TASK-25 — Full suite run, missing-database check and CHANGELOG**
  - **Files:** `CHANGELOG.md` (Modify)
  - **Change:** Run both suites. Run MT-03 with `gamedefs.db` absent and confirm placeholder slots plus the "Item data unavailable" notice with no crash (EC-04). Run MT-01 and MT-02 on device. Add the card UI entry to `CHANGELOG.md` and bump `bundleVersion` per `conditional/versioning.md`.
  - **Covers:** AC-08, AC-14, SC-06
  - **Depends on:** TASK-24
  - **Done when:** Both suites report 100% pass, MT-01 to MT-03 pass, and `CHANGELOG.md` carries the entry.

- [x] **TASK-26 — Realign the item detail pane to the corrected spec**
  - **Files:** `Assets/Scripts/UI/Components/ItemDetailFormatter.cs` (Modify), `Assets/Tests/EditMode/UI/ItemDetailFormatterTests.cs` (Modify)
  - **Change:** Spec v1.0 was corrected on 2026-10-26 (§16 Minor row, Case 1): FR-03 and AC-10 no longer name `Resist` and `Weight`, which T00001's `ItemDef` does not have. Rename the two rows to `Attribute` (from `def.Attrib`) and `Quality` (from `def.Quality`), and append the six stat requirements FR-03 has always required — `ReqStr`, `ReqDex`, `ReqRec`, `ReqInt`, `ReqWis`, `ReqLuc` — with `0` for each in the `def == null` branch. Update the expected strings in the EditMode fixture to assert all eleven rows.
  - **Covers:** AC-10, FR-03
  - **Depends on:** TASK-11
  - **Done when:** `ItemDetailFormatterTests` asserts all eleven rows and passes, and no label in the detail pane names a column `ItemDef` does not carry.

- [x] **TASK-27 — Build the character sheet's eight equipment slots into its prefab**
  - **Files:** `Assets/Editor/CardUIPrefabBuilder.cs` (Modify), `Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` (Modify), `Assets/Prefabs/UI/HUDCanvas.prefab` (Modify), `Assets/Tests/PlayMode/UI/CardStackTests.cs` (Modify)
  - **Change:** The prefab shipped with no `ItemSlot` objects and an empty `equipmentSlots` list, so the binding loop ran zero times: no equipment rendered and the detail pane was unreachable (investigation.md, root cause confirmed). Add `BuildCharacterSheetCardPrefab()` creating eight `ItemSlot.prefab` instances in a 4 × 2 grid at 64 dp with 8 dp gaps, wire `equipmentSlots` through `SerializePrivate`, and re-mount `HUDCanvas` in the same pass so its nested instance tracks the new fileIDs.
  - **Covers:** FR-03, AC-09, AC-10
  - **Depends on:** TASK-13, TASK-16
  - **Done when:** `CardStackTests.AC09_ShippedCharacterSheetPrefab_CarriesEightEquipmentSlots` passes against the shipped prefab.

- [x] **TASK-28 — Hold the HUD to the amended AC-18 allocation budget**
  - **Files:** `Assets/Scripts/UI/Hud/ResourceBar.cs` (Modify), `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` (Modify)
  - **Change:** Spec v1.1 replaced AC-18's literal 0 B with a budget. Keep `ResourceBar`'s formatting allocation-free (cached `char[]`, digit-wise `AppendInt`, `TMP_Text.SetCharArray`) and assert it strictly; assert the end-to-end HUD update against the ≤ 192 B budget over 20,000 isolated updates, and split AC-20's frame tracking into its own test.
  - **Covers:** FR-05, AC-18, AC-20, SC-03, NFR-02
  - **Depends on:** TASK-05, TASK-21
  - **Done when:** `HudAllocationTests` passes with no `[Ignore]`, and `AC18_ResourceBarFormatting_AllocatesNothing` fails if per-update string formatting returns.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | EditMode — `CardModalControllerTests` (open pushes) | TASK-09 |
| AC-02 | Automated | EditMode — `CardModalControllerTests` (duplicate open ignored) | TASK-09 |
| AC-03 | Automated | PlayMode — `CardStackTests` (close pops one) | TASK-20 |
| AC-04 | Automated | PlayMode — `CardStackTests` (gameplay touch blocked) | TASK-20 |
| AC-05 | Automated | EditMode — `VirtualizedGridTests` (cell-count bound) | TASK-08 |
| AC-06 | Automated | PlayMode — `InventoryScrollTests` (scroll to end and back) | TASK-19 |
| AC-07 | Automated | PlayMode — `InventoryScrollTests` (empty bag) | TASK-19 |
| AC-08 | Automated | EditMode — `ItemSlotTests` (unresolved key 99,99) | TASK-07 |
| AC-09 | Automated | PlayMode — `CardStackTests` (3 filled, 5 empty) | TASK-20 |
| AC-10 | Automated | PlayMode — `CardStackTests` (slot detail) | TASK-20 |
| AC-11 | Automated | PlayMode — `CardStackTests` (level 80, enchant 20) | TASK-20 |
| AC-12 | Automated | EditMode — `ItemMallCardTests` (30 rows → 5 pages) | TASK-12 |
| AC-13 | Automated | PlayMode — `ItemMallPagingTests` (swipe to page 2) | TASK-22 |
| AC-14 | Automated | EditMode — `ItemMallCardTests` (0 rows → empty state) | TASK-12 |
| AC-15 | Automated | EditMode — `ResourceBarTests` (450/900 → 0.5) | TASK-05 |
| AC-16 | Automated | EditMode — `ResourceBarTests` (0/0 → 0.0) | TASK-05 |
| AC-17 | Automated | EditMode — `ResourceBarTests` (1000/900 → 1.0) | TASK-05 |
| AC-18 | Automated | PlayMode — `HudAllocationTests` (300-frame recorder) | TASK-21 |
| AC-19 | Automated | PlayMode — `HudAllocationTests` (mock fixture binding) | TASK-21 |
| AC-20 | Automated | PlayMode — `HudAllocationTests` (StateChanged propagation) | TASK-21 |
| AC-21 | Automated | PlayMode — `InventoryScrollTests` (≥ 55 FPS) | TASK-19 |
| AC-22 | Automated | PlayMode — `CardSafeAreaTests` | TASK-23 |
| AC-23 | Automated | PlayMode — `CardTouchTargetTests` | TASK-24 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `git checkout -b T00003` in `shaiya-mobile/` | Before the first edit, per the Mandatory Branch Gate | `git checkout <base> && git branch -D T00003` |
| 2 | In the Editor: Window → Package Manager → install 2D Sprite if `com.unity.2d.sprite` is absent (required by the sprite atlas) | Before TASK-02 | Remove the package entry from `Packages/manifest.json` |
| 3 | Run both suites: `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` then `-testPlatform PlayMode` | TASK-25 | N/A — read-only |
| 4 | Build to an Android device and an iPhone for MT-01 and MT-02 | TASK-25 | N/A — read-only |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 3 | 2026-10-26 | 1.1 | Appended TASK-27 (character sheet equipment slots, from investigation.md) and TASK-28 (AC-18 allocation budget, from spec v1.1) | TASK-27, TASK-28 |
| 2 | 2026-10-26 | 1.0 | Appended TASK-26 to realign the item detail pane after the Case 1 spec correction of 2026-10-26 (verify run v2); Plan Status returned to In Progress | TASK-26 |
| 1 | 2026-10-25 | 1.0 | Created plan | All |
