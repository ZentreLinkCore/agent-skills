# Feature Specification — Mobile Card UI System

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00003 |
| Feature Name | Mobile Card UI System |
| Created Date | 2026-10-25 |
| Specification Version | 1.1 |
| Status | Approved |

---

## 1. Overview

- **What is being built:** A card-based mobile UI layer — inventory grid, character equipment sheet, Item Mall carousel and an always-on HP/MP/SP HUD — mounted on the T00002 safe-area canvas and bound to T00001's local definition database.
- **Problem it solves:** The legacy desktop client scatters player information across seven free-floating windows positioned by absolute pixel coordinates per screen resolution, which is unusable with two thumbs on a phone.
- **Why this feature exists:** Players need to see and manage their character, items and purchases on a phone screen; this is the first milestone that puts player-facing data on screen.

---

## 2. Objective

### Main Goals

1. Replace the desktop window set with animated card overlays sized to the safe area.
2. Render inventory and equipment from `GameDatabase` item definitions through a recycling grid that does not allocate per item.
3. Present the Item Mall as a paged carousel over `product_defs`.
4. Provide an always-visible HP/MP/SP HUD that updates without per-frame allocation.

### Expected Outcome

A player can open the inventory card and see their items in a scrollable grid, open the character card and see equipped items and stats, browse the Item Mall carousel, and read live HP, MP and SP at all times — all within the device safe area, with every control reachable by thumb.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Inventory grid scrolls smoothly with a full bag | ≥ 55 FPS while scrolling 200 slots | `Assets/Tests/PlayMode/UI/InventoryScrollTests.cs` |
| SC-02 | Grid cell reuse holds the instantiated cell count flat | Instantiated cells ≤ visible rows + 2, regardless of item count | `Assets/Tests/EditMode/UI/VirtualizedGridTests.cs` |
| SC-03 | HUD updates stay inside their allocation budget | `ResourceBar`'s own formatting: 0 B. End to end: ≤ 192 B per update, the UI framework's floor | `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` |
| SC-04 | Every card control meets the minimum touch target | ≥ 48 × 48 dp with ≥ 8 dp margin | `Assets/Tests/PlayMode/UI/CardTouchTargetTests.cs` |
| SC-05 | All cards and the HUD stay inside the safe area | 0 px outside `Screen.safeArea` on a simulated notch device | `Assets/Tests/PlayMode/UI/CardSafeAreaTests.cs` |
| SC-06 | EditMode and PlayMode suites pass | 100% pass | Unity Test Runner, both suites |

---

## 3. Background and Motivation

- **Current limitation:** The desktop client positions seven sheets (`SHEET_STATUS`, `SHEET_ITEM`, `SHEET_SKILL`, `SHEET_QUEST`, `SHEET_GUILD`, `SHEET_SUB`, `SHEET_OPTION`) plus twelve HUD elements by absolute pixel coordinates, duplicated per resolution — `Shaiya Core Client/CONFIG.INI:116-168`.
- **Business or technical reason:** The ROADMAP assigns the card UI to T00003 as the milestone that makes the client usable rather than merely runnable.
- **Why this solution is needed:** Absolute-positioned overlapping windows cannot be adapted to a 400 px-wide safe area; a card model with one card in focus at a time is the standard mobile answer and is what `conditional/mobile-game.md` §2.B requires.

---

## 4. Scope

### Included

- `CardModalController` managing a card stack: open, close, back-navigation, and open/close animation.
- Inventory card with a recycling grid of item slots.
- Character card showing equipment slots and character stats.
- Item Mall card as a paged, horizontally scrolling carousel over `product_defs`.
- Always-on HUD with HP, MP and SP bars.
- `ItemSlot` and `ResourceBar` reusable components.
- A UI sprite atlas for card and slot sprites.
- A mock dynamic-state provider so the cards are testable before T00005 lands.

### Not Included

- Live inventory, equipment, gold and HP/MP/SP values from the server — deferred to T00005; this ticket binds to an interface with a mock implementation.
- Item Mall purchase transactions — deferred to T00005, which owns the authenticated round trip.
- Item and product icon artwork extraction from `data.saf` — unassigned; see Q-03. Slots render a shared placeholder sprite. (`ItemDef` carries no icon column in T00001's model, so there is no per-item icon key to render against yet; see §15 D-05.)
- Quest, guild, options, sub, minimap, map board and chat cards — not named by the ROADMAP for this milestone; see Q-02.
- Reward, Roulette, Settings, NPC and Teleport panels — this build's custom panels, deferred pending Q-04.
- Drag-and-drop item movement, item use, equip and unequip actions — these are server transactions, deferred to T00005.
- Skill card and skill bar binding — deferred to T00006.
- Floating damage numbers and world-space health bars — deferred to T00006; those are world-space, not card UI.

---

## 5. User Flow

### Flow 1 — Open and browse the inventory (Player)

**Entry point:** The inventory button on the HUD.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps the inventory button | `CardModalController.Open("Inventory")` pushes the card and plays a 200 ms slide-in | Inventory card is on screen and focused |
| 2 | Scrolls the grid | `VirtualizedGrid` recycles cells, rebinding each to the item at its new index | Scroll is smooth; instantiated cell count does not grow |
| 3 | Taps an item slot | `ItemSlot` raises `SlotSelected(slotIndex)` | The slot shows a selected state; the item's name and stats appear in the card's detail area |
| 4 | Taps the close button, or the device back gesture | `CardModalController.Close()` pops the top card | Inventory card slides out; the HUD remains visible |

**Failure paths:**

- Step 2, when the bag is empty: the grid renders 0 cells and an empty-state message → "No items" is shown, not a blank panel.
- Step 3, when `GameDatabase.GetItem(type, typeId)` returns no definition: the slot renders the placeholder sprite and the name "Unknown item (type, typeId)" → no exception is thrown and the grid keeps scrolling.
- Step 1, when the inventory card is already open: the call is ignored → no duplicate card is pushed.

### Flow 2 — Inspect the character sheet (Player)

**Entry point:** The character button on the HUD.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps the character button | `CardModalController.Open("Character")` pushes the card | Character card shows equipment slots and stats |
| 2 | Taps an equipment slot | The slot raises `SlotSelected` | The equipped item's stats appear in the detail area |
| 3 | Taps close | The card pops | The HUD remains visible |

**Failure paths:**

- Step 1, when an equipment slot is empty: the slot renders its silhouette placeholder → the layout does not collapse.
- Step 2, when the equipped item's definition is missing: the detail area shows "Unknown item" → no exception.

### Flow 3 — Browse the Item Mall (Player)

**Entry point:** The Item Mall button on the HUD.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps the Item Mall button | `CardModalController.Open("ItemMall")` pushes the card and loads `product_defs` | Carousel shows the first page of products with name, count and `BuyCost` |
| 2 | Swipes horizontally | The carousel pages, recycling tiles | The next page renders; the page indicator updates |
| 3 | Taps a product tile | The tile raises `ProductSelected(productCode)` | Product detail appears; no purchase occurs |

**Failure paths:**

- Step 1, when `product_defs` is empty or the database is unavailable: the carousel shows "Item Mall unavailable" → no exception, and the card can still be closed.
- Step 3, when the product's referenced item definition is missing: the tile shows the product code and `BuyCost` with the placeholder sprite → no exception.

### Flow 4 — Read live resources (Player)

**Entry point:** Always visible while in the world.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Takes damage (state provider pushes a new HP value) | `StatusHud` updates the HP bar fill and its label through a cached `StringBuilder` | Bar and label reflect the new value within 1 frame, with no allocation |
| 2 | Opens a card | The HUD stays visible behind or beside the card | HP/MP/SP remain readable |

**Failure paths:**

- Step 1, when the reported current value exceeds the maximum: the fill clamps to `1.0` and the label shows the raw values → no visual overflow.
- Step 1, when the maximum is `0`: the fill is `0.0` and no division by zero occurs → the bar renders empty.

---

## 6. Functional Requirements

### FR-01 — Card modal stack

- **Requirement ID:** FR-01
- **Description:** The system must present cards as a managed stack with one card focused at a time.
- **Expected Behavior:** `CardModalController.Open(string cardId)` pushes a card and plays a 200 ms slide-in; opening an already-open card is ignored. `Close()` pops the topmost card only. Back-navigation closes the topmost card; with no card open it is ignored. Cards render above the HUD and consume touches so gameplay input is blocked while a card is open.
- **Verified by:** AC-01, AC-02, AC-03, AC-04

### FR-02 — Inventory card with recycling grid

- **Requirement ID:** FR-02
- **Description:** The system must display bag contents in a scrollable grid that recycles cells.
- **Expected Behavior:** The grid instantiates at most `visibleRows + 2` rows of cells regardless of item count, rebinding each cell on scroll. Each cell shows the item icon, stack count and rarity frame from `GameDatabase.GetItem(byte type, byte typeId)`. An empty bag shows a "No items" empty state. A missing definition renders the placeholder sprite and "Unknown item (type, typeId)".
- **Verified by:** AC-05, AC-06, AC-07, AC-08

### FR-03 — Character equipment sheet

- **Requirement ID:** FR-03
- **Description:** The system must display equipment slots and character stats on a card.
- **Expected Behavior:** The card renders one slot per equipment position, each showing the equipped item's icon or a silhouette placeholder when empty, plus the character's level (bounded by `LevelCap` 80), stats and enchant level (bounded by `EnchantCap` 20). Selecting a slot shows the item's `AttackFighter` / `AttackMage`, `DefenseFighter` / `DefenseMage`, `Attrib`, `Quality`, `ReqLevel` and the six stat requirements (`ReqStr`, `ReqDex`, `ReqRec`, `ReqInt`, `ReqWis`, `ReqLuc`).
- **Verified by:** AC-09, AC-10, AC-11

### FR-04 — Item Mall carousel

- **Requirement ID:** FR-04
- **Description:** The system must present Item Mall products as a paged horizontal carousel.
- **Expected Behavior:** The carousel reads `product_defs` (`ProductCode`, `ProductName`, `BuyCost`, and the product's item slots, each carrying a single `ItemId` and `ItemCount`), rendering one tile per product with the resolved item name, `ItemCount` and `BuyCost`. Horizontal swipe pages the carousel and updates a page indicator. Tiles are recycled on paging. An empty or unavailable product set shows "Item Mall unavailable". No purchase is performed.
- **Verified by:** AC-12, AC-13, AC-14

### FR-05 — HP/MP/SP HUD

- **Requirement ID:** FR-05
- **Description:** The system must display live HP, MP and SP without per-frame allocation.
- **Expected Behavior:** Three `ResourceBar` instances render `current / max` as a fill fraction clamped to `0.0`–`1.0` and a text label formatted into a cached character buffer, with no string produced per update. A `max` of `0` yields a `0.0` fill and no division by zero. A `current` above `max` clamps the fill to `1.0` while the label shows the raw values. The HUD remains visible while cards are open.
- **Verified by:** AC-15, AC-16, AC-17, AC-18

### FR-06 — Dynamic state provider boundary

- **Requirement ID:** FR-06
- **Description:** The system must read dynamic state through an interface so T00005 can supply the real feed without changing card code.
- **Expected Behavior:** `IPlayerStateProvider` exposes bag contents, equipped items, and current/max HP, MP and SP, and raises a change event. `MockPlayerStateProvider` implements it with fixture data for development and tests. No card references a network type.
- **Verified by:** AC-19, AC-20

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Cards render only data the provider supplies; no credential, token or account identifier is displayed or logged; details in §13 | 0 secrets rendered or logged |
| NFR-02 | Performance | Inventory scrolling holds frame rate with a full bag, and HUD updates stay inside their allocation budget | ≥ 55 FPS scrolling 200 slots; HUD label formatting 0 B, HUD update ≤ 192 B |
| NFR-03 | Scalability | Grid and carousel cost is bounded by visible cells, not by total item count | Instantiated cells ≤ visible rows + 2 at any item count |
| NFR-04 | Maintainability | Cards follow the documented layout and the T00002 canvas contract | `shaiya-mobile/README.md` Project Layout; `conditional/mobile-game.md` §2.B |
| NFR-05 | Reliability | A missing or malformed definition never throws and never blanks the card | Placeholder rendered; card stays interactive and closable |

---

## 8. Technical Design

### Architecture

- **Where it fits:** The Unity client at `shaiya-mobile/`, layer `UI`, mounted on the T00002 safe-area canvas.
- **Pattern followed:** Unity UGUI components inside the `UI` assembly, per `conditional/mobile-game.md` §1 and §2.B — reference: `Assets/Prefabs/UI/HUDCanvas.prefab` and `Assets/Scripts/UI/SafeAreaAdapter.cs` (T00002).

| Component | Status | Path |
| --- | --- | --- |
| `UI.asmdef` | Extended | `Assets/Scripts/UI/UI.asmdef` |
| `CardModalController` | New | `Assets/Scripts/UI/Cards/CardModalController.cs` |
| `InventoryCard` | New | `Assets/Scripts/UI/Cards/InventoryCard.cs` |
| `CharacterSheetCard` | New | `Assets/Scripts/UI/Cards/CharacterSheetCard.cs` |
| `ItemMallCard` | New | `Assets/Scripts/UI/Cards/ItemMallCard.cs` |
| `StatusHud` | New | `Assets/Scripts/UI/Hud/StatusHud.cs` |
| `ResourceBar` | New | `Assets/Scripts/UI/Hud/ResourceBar.cs` |
| `ItemSlot` | New | `Assets/Scripts/UI/Components/ItemSlot.cs` |
| `VirtualizedGrid` | New | `Assets/Scripts/UI/Components/VirtualizedGrid.cs` |
| `IPlayerStateProvider` | New | `Assets/Scripts/UI/State/IPlayerStateProvider.cs` |
| `MockPlayerStateProvider` | New | `Assets/Scripts/UI/State/MockPlayerStateProvider.cs` |
| `GameDatabase` | Reused | `Assets/Scripts/Data/GameDatabase.cs` (T00001) |
| `HUDCanvas` prefab | Extended | `Assets/Prefabs/UI/HUDCanvas.prefab` (T00002) |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `InventoryCard` prefab | `Assets/Prefabs/UI/Cards/InventoryCard.prefab` | New | Card shell, grid viewport, detail area, close button |
| `CharacterSheetCard` prefab | `Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` | New | Equipment slot layout and stat rows |
| `ItemMallCard` prefab | `Assets/Prefabs/UI/Cards/ItemMallCard.prefab` | New | Paged carousel and page indicator |
| `StatusHud` prefab | `Assets/Prefabs/UI/Hud/StatusHud.prefab` | New | HP/MP/SP bars plus the card-open buttons |
| `ItemSlot` prefab | `Assets/Prefabs/UI/Components/ItemSlot.prefab` | New | Pooled 48 dp slot cell |
| `UI-Cards` atlas | `Assets/UI/Atlases/UI-Cards.spriteatlas` | New | Sprite atlas for card and slot sprites |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `CardStack` | `CardModalController` | `List<string>` of card ids | Open and Close |
| `Bag` | `IPlayerStateProvider` | `IReadOnlyList<InventorySlotState>` | Provider raises `StateChanged` |
| `Equipment` | `IPlayerStateProvider` | `IReadOnlyList<InventorySlotState>` | Provider raises `StateChanged` |
| `Resources` | `IPlayerStateProvider` | `(int hp, int hpMax, int mp, int mpMax, int sp, int spMax)` | Provider raises `StateChanged` |
| `ScrollOffset` | `VirtualizedGrid` | `float` | Scroll drag |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Open Inventory card | N/A — local `GameDatabase` lookup, no network call in this ticket | Card renders immediately | Grid binds to the provider's bag | Placeholder sprite and "Unknown item" per slot |
| Open Item Mall card | N/A — local `product_defs` read, no network call in this ticket | Card renders immediately | Carousel binds to `product_defs` | "Item Mall unavailable" empty state |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| N/A — no endpoint is defined or called; live state arrives through T00005 | N/A | N/A | N/A | N/A |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| N/A — no backend classes; all classes are listed under Architecture | N/A | N/A | N/A |

**Request / response contract** — N/A — no endpoint is defined or called by this ticket.

```jsonc
// Request
// N/A — no network contract in T00003.
```

```jsonc
// 200 Success
// N/A — no network contract in T00003.
```

```jsonc
// 4xx Error
// N/A — no network contract in T00003.
```

**Processing logic**

1. `CardModalController.Open(cardId)` checks the stack, pushes the card, and starts the slide-in coroutine with a cached `WaitForSeconds`.
2. `InventoryCard.Bind(provider)` subscribes to `StateChanged` and hands the bag list to `VirtualizedGrid`.
3. `VirtualizedGrid` computes the visible index window from the scroll offset and rebinds only the cells whose index changed.
4. `ItemSlot.Bind(slotState)` calls `GameDatabase.GetItem(slotState.Type, slotState.TypeId)` and renders the icon, count and frame, falling back to the placeholder when the lookup returns none.
5. `StatusHud.OnStateChanged` writes each bar's fill and rebuilds its label into a cached `StringBuilder`.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| `item_defs` | Reused | Item icon, name, stats and requirements — created by T00001 |
| `product_defs` | Reused | Item Mall product rows — created by T00001 |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| `item_defs.Type` | byte | No | — | part of the composite lookup key | Reused (T00001 FR-01) |
| `item_defs.TypeId` | byte | No | — | part of the composite lookup key | Reused (T00001 FR-01) |
| `item_defs.ItemName` | string | No | — | — | Reused |
| `item_defs.ItemId` | int | No | — | single-id lookup key | Reused — the id `product_defs` rows resolve against |
| `product_defs.ProductCode` | string | No | — | lookup key | Reused (T00001 FR-04) |
| `product_defs.BuyCost` | int | No | — | — | Reused |

**Relationships:** each `product_defs` item slot carries a single `ItemId`, which resolves to `item_defs.ItemId` through `GameDatabase.TryGetItemById`. The resolved `ItemDef` then supplies the composite key `(Type, TypeId)` that `ItemSlot` binds against. (T00001's product model carries no `ItemType` / `ItemTypeID` pair.)

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| N/A — this ticket creates no table and changes no schema; `gamedefs.db` is produced by T00001 | N/A | N/A |

**Data backfill / seed:** `MockPlayerStateProvider` supplies fixture bag, equipment and resource values for development and tests. It seeds no database.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| N/A — no external service is contacted by this ticket | N/A | N/A | N/A | N/A | N/A |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | No card is open | `Open("Inventory")` is called | The inventory card is on screen within 200 ms and the stack depth is 1 |
| AC-02 | FR-01 | The inventory card is open | `Open("Inventory")` is called again | The call is ignored and the stack depth stays 1 |
| AC-03 | FR-01 | Inventory then Character are open (stack depth 2) | `Close()` is called once | Only the character card is removed; stack depth is 1 and inventory is visible |
| AC-04 | FR-01 | A card is open | A touch lands on the gameplay area behind the card | The card consumes the touch and `MobileInputManager.MoveInput` stays `Vector2.zero` |
| AC-05 | FR-02 | A bag of 200 items, 5 rows visible | The inventory card opens | At most 7 rows of cells are instantiated |
| AC-06 | FR-02 | A bag of 200 items | The grid is scrolled to the end and back | The instantiated cell count is unchanged and every visible cell shows the item at its index |
| AC-07 | FR-02 | An empty bag | The inventory card opens | The grid renders 0 cells and the text "No items" is visible |
| AC-08 | FR-02 | A bag slot holds type `99`, typeId `99`, absent from `item_defs` | The slot binds | The placeholder sprite renders and the label reads "Unknown item (99, 99)"; no exception is thrown |
| AC-09 | FR-03 | A character with 3 of 8 equipment slots filled | The character card opens | The 3 filled slots show their item icons and the 5 empty slots show silhouette placeholders |
| AC-10 | FR-03 | The character card is open | An equipped item slot is tapped | The detail area shows that item's attack, defense, `Attrib`, `Quality` and `ReqLevel`, plus the six stat requirements |
| AC-11 | FR-03 | A character at level 80 with an enchant level of 20 | The character card opens | Level renders as `80` and enchant as `20`, neither clamped lower |
| AC-12 | FR-04 | `product_defs` holds 30 rows, 6 tiles per page | The Item Mall card opens | Page 1 shows 6 tiles with resolved name, `ItemCount` and `BuyCost`; the indicator reads page 1 of 5 |
| AC-13 | FR-04 | The carousel is on page 1 | The user swipes left | Page 2 renders, the indicator reads 2 of 5, and no additional tiles are instantiated |
| AC-14 | FR-04 | `product_defs` is empty | The Item Mall card opens | "Item Mall unavailable" is shown and the close button still works |
| AC-15 | FR-05 | HP 450 of 900 | The HUD renders | The HP bar fill is `0.5` and the label reads `450 / 900` |
| AC-16 | FR-05 | HP max is `0` | The HUD renders | The fill is `0.0`, the label reads `0 / 0`, and no exception is thrown |
| AC-17 | FR-05 | HP 1000 of 900 | The HUD renders | The fill clamps to `1.0` and the label reads `1000 / 900` |
| AC-18 | FR-05 | The HUD is bound and its values change on every update | 20,000 consecutive HUD updates are measured in isolation | `ResourceBar`'s own label formatting allocates 0 B, and the end-to-end allocation attributable to HUD updates averages ≤ 192 B per update |
| AC-19 | FR-06 | `MockPlayerStateProvider` supplies a fixture bag | The inventory card binds | The grid shows the fixture items without referencing any network type |
| AC-20 | FR-06 | A card is bound to the provider | The provider raises `StateChanged` with new resources | The HUD reflects the new values within 1 frame |
| AC-21 | NFR-02 | A bag of 200 items | The grid is scrolled continuously for 5 seconds | The frame rate stays at or above 55 FPS |
| AC-22 | NFR-04 | A simulated device with a 100 px top inset and a home bar | Every card and the HUD are opened in turn | No UI rect falls outside `Screen.safeArea` |
| AC-23 | NFR-04 | Every card is open in turn | Each interactive rect is measured in dp | Each is ≥ 48 × 48 dp with ≥ 8 dp margin |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | A bag slot references an item type/typeId absent from `item_defs` | Placeholder sprite and "Unknown item (type, typeId)"; no exception | AC-08 |
| EC-02 | Empty data | The bag is empty, or `product_defs` returns no rows | "No items" / "Item Mall unavailable" empty state; card stays closable | AC-07, AC-14 |
| EC-03 | Permission | N/A — no card action is privileged in this ticket; every action is local and read-only, and purchases are deferred to T00005 | No authorization check is required or performed | AC-19 |
| EC-04 | Failure | `GameDatabase` is not initialised (T00001 not yet run on device) | Cards open with placeholder slots and an "Item data unavailable" notice; no exception | AC-08, AC-14 |
| EC-05 | Unexpected behavior | The same card is opened twice rapidly, or close is pressed on an empty stack | Duplicate open ignored; close on an empty stack is a no-op | AC-02, AC-03 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `VirtualizedGrid.ComputeVisibleWindow` | 0 items; fewer items than visible rows; 200 items at top, middle and end offsets | AC-05, AC-06 |
| `ItemSlot.Bind` | Known item; unknown composite key; empty slot; stack count 1 and 99 | AC-08, AC-09 |
| `ResourceBar.ComputeFill` | 450/900 → 0.5; 0/0 → 0.0; 1000/900 → 1.0; negative current → 0.0 | AC-15, AC-16, AC-17 |
| `CardModalController` | Open pushes; duplicate open ignored; close pops one; close on empty stack is a no-op | AC-01, AC-02, AC-03 |
| `ItemMallCard.BuildPages` | 30 rows at 6 per page → 5 pages; 0 rows → empty state; 7 rows → 2 pages | AC-12, AC-14 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| Inventory open and scroll | Bootstrap scene, mock provider with 200 items | Cell count bounded; items correct at every offset; ≥ 55 FPS | AC-05, AC-06, AC-21 |
| Card stack behaviour | Bootstrap scene, open Inventory then Character | Close pops one card; gameplay touch blocked while open | AC-03, AC-04 |
| HUD update flow | Bootstrap scene, provider pushes changing values 300 frames | Values correct within 1 frame; HUD update allocation inside the AC-18 budget | AC-18, AC-20 |
| Item Mall paging | Bootstrap scene, 30 fixture products | 5 pages; swipe advances; tiles recycled | AC-12, AC-13 |
| Safe area and touch targets | Simulated 100 px inset device | No UI outside safe area; every rect ≥ 48 dp | AC-22, AC-23 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Android device build with the mock provider | Open each card in turn, scroll the inventory, swipe the Item Mall | All cards reachable by thumb; scrolling is smooth; nothing under the cutout | AC-21, AC-22, AC-23 |
| MT-02 | iPhone build with a notch and home indicator | Open each card, rotate the device | Cards and HUD clear the notch and home indicator in both orientations | AC-22 |
| MT-03 | Device build with `gamedefs.db` absent from StreamingAssets | Open the inventory and Item Mall cards | Placeholder slots and the "Item data unavailable" notice; no crash | AC-08, AC-14 |

**Test command:** Unity Test Runner — EditMode and PlayMode suites, or `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` and `-testPlatform PlayMode`.

---

## 13. Security Considerations

### Authentication

- N/A — this ticket performs no authentication. The cards read local definition data and a mock state provider; the authenticated session is introduced by T00005.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Player (local device user) | Open, browse and close cards; select slots and products | N/A — every action in this ticket is local and read-only; no privileged action exists |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `ItemSlot` composite key (`type`, `typeId`) | Both bytes; the pair must resolve in `item_defs` | Unresolved pair renders the placeholder and "Unknown item (type, typeId)"; no exception |
| `ResourceBar` (`current`, `max`) | Integers; `max ≥ 0`; fill clamped to `0.0`–`1.0` | `max == 0` yields fill `0.0`; `current > max` clamps to `1.0` |
| `CardModalController.Open(cardId)` | Non-empty string matching a registered card | Unregistered id is rejected, a warning is logged, and no card is pushed |
| `ItemMallCard` page index | `0 ≤ page < pageCount` | Out-of-range page request is clamped to the nearest valid page |

### Data Protection

- **Sensitive fields:** N/A — the cards render item, product and resource values only. No account identifier, password, token, email or payment detail is handled in this ticket.
- **Exposure rules:** Item and product values are not logged in release builds. The "Unknown item" warning logs only the numeric composite key.
- **Write protection:** The cards are read-only: no card writes to `gamedefs.db`, and the state provider interface exposes no setter. Item use, equip and purchase are deferred to T00005, where server authority applies.

### API Security

- **Object access (IDOR):** N/A — no record ID crosses a trust boundary in this ticket; all reads are local and already on the device.
- **Mass assignment:** N/A — no request binding exists in this ticket.
- **Rate limits:** N/A — no network route exists in this ticket. When T00005 adds the purchase flow, rate limiting belongs to that ticket's server round trip.

---

## 14. Implementation Notes

- **Conventions to follow:** `conditional/mobile-game.md` §1, §2.B, §2.D; `conditional/code-quality.md`; `conditional/performance.md` for grid virtualisation; the T00002 canvas contract in `Assets/Prefabs/UI/HUDCanvas.prefab`.
- **Do not change:** `Assets/Scripts/Data/**` and `Assets/StreamingAssets/gamedefs.db` (T00001 owns the data bridge; cards consume it read-only); `Assets/Scripts/Input/**` and `Assets/Scripts/Core/**` (T00002); `Assets/Scripts/Network/**` (T00005); `Assets/Scripts/Combat/**` and `Assets/Scripts/Entities/**` (T00006); `Server Files/`, `Shaiya Core Client/`, `Database/*.bak`, `Tools/`, `tools/`, `graphify-out/`, `.agents/specs/shaiya-mobile/ROADMAP.md`.
- **Known pitfalls:** Items are addressed by a **composite key** `(byte type, byte typeId)`, not a single id — a single-id lookup will silently collide across item types. Instantiating a slot per item will appear to work with fixture data and fall over with a real bag, so the recycling window must be asserted by test, not by eye. The label must be formatted into a cached character buffer per bar, never with string interpolation, `StringBuilder.ToString()` or `StringBuilder.Append(int)` — the last of these formats through `int.ToString()` on Mono and allocates. Note the floor beneath that: every text-setting API in `com.unity.ugui` 2.6.0 allocates on each call (`TMP_Text.SetText(StringBuilder)`, `TMP_Text.SetCharArray` even with identical content, and `UnityEngine.UI.Text.text`), which is why AC-18 is a budget rather than 0 B. The HUD must stay outside the card stack's canvas group, or opening a card will fade it out. `product_defs` rows reference items by a single `ItemId`, not by the composite key — resolve the row with `GameDatabase.TryGetItemById`, then bind `ItemSlot` with the `(Type, TypeId)` the returned `ItemDef` carries.
- **Config / environment:** No new package beyond T00002's set. The sprite atlas requires `com.unity.2d.sprite` if it is not already present in the URP template.
- **Deployment / rollback:** Not deployed independently; ships with the client build. Rollback is `git revert` of the T00003 branch merge, which removes the card layer and leaves T00002's canvas intact.
- **Review findings:** code-review v1 #1 — modal resting positions must be cached in CardModalController to prevent animation drift → fixed 2026-10-25; #2 — ItemMallCard item lookups must use non-throwing TryGetItemById → fixed 2026-10-25; #3 — item detail inspect stat formatting must be centralized in ItemDetailFormatter → fixed 2026-10-25. verify v2 #1 — editor scripts must compile, or the whole suite is unrunnable → fixed 2026-10-26; #2 — `HUDCanvas.prefab` must hold real prefab instances of the HUD and cards, and runtime (non-editor) code must register and bind them, or a device build shows nothing → fixed 2026-10-26; #3 — `ItemMallCard.prefab` must register its six product tiles → fixed 2026-10-26; #4 — a horizontal swipe must page the carousel, not only the prev/next buttons → fixed 2026-10-26; #5 — an uninitialised `GameDatabase` must show "Item data unavailable", distinct from an empty bag or catalog → fixed 2026-10-26; #6 — the item detail pane must show the six stat requirements → fixed 2026-10-26; #7 — the detail pane must not label columns `ItemDef` does not carry → fixed 2026-10-26; #8 — a provider state change must not reset a scrolled grid to the top → fixed 2026-10-26; #10 — every AC test must be able to fail, and must measure the shipped prefabs rather than a hierarchy it built → fixed 2026-10-26; #9 — the HUD must stay inside its allocation budget: `ResourceBar`'s own formatting allocates 0 B and the end-to-end update stays under 192 B → fixed 2026-10-26, after AC-18 was amended to a budget in spec v1.1 (the original 0 B is unreachable while the UI framework allocates on every text-setting call). design-review v1 #1 — interactive controls must be sized in dp through `CanvasMetrics`, never in raw canvas units: with the mandated 1920 × 1080 scaler, 48 units is ~18 dp, not 48 dp → fixed 2026-10-26; #2 — the type ramp must clear a 12 dp floor → fixed 2026-10-26; #3 — any surface carrying a white label must clear WCAG AA 4.5:1, recorded and re-measured in `CardPalette` → fixed 2026-10-26; #4 — the card chrome and placeholder sprites must exist and be packed into `UI-Cards.spriteatlas` → corrected and split 2026-10-26: #4a (chrome) **accepted as-is** for this milestone — the flat tinted treatment is cosmetic, since `ItemSlot.prefab` distinguishes every state by colour; #4b (real item icons) is out of scope by §4 / Q-03 and belongs to T00004's Q-04, the same question recorded twice. code-review v2 #4 — inventory slot selection must immediately refresh the active grid cells → fixed 2026-10-27; #5 — clicking unpopulated or out-of-range equipment slots must dismiss the detail panel → fixed 2026-10-27; #6 — unused coroutine wait fields must be pruned → fixed 2026-10-27; #7 — unused grid tracking fields must be pruned → fixed 2026-10-27; #8 — CanvasMetrics calculations must guard against non-positive screen dimensions and dpi → fixed 2026-10-27.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | T00002 has landed, so the safe-area canvas, `UI.asmdef` and the input façade exist | Every card has nowhere to mount; the ticket cannot start | Unconfirmed — T00002 spec is Draft, 0/21 tasks |
| A-02 | T00001 has landed, so `GameDatabase` and `gamedefs.db` exist | Cards render placeholders only; AC-08's fallback path becomes the normal path | Unconfirmed — T00001 is 1/5 tasks |
| A-03 | The bag holds at most a few hundred slots, so a recycling grid is sufficient and no paging is needed | A much larger bag needs paging on top of recycling | Unconfirmed — no slot count found on disk (Q-01) |
| A-04 | Eight equipment slots is a reasonable starting layout | The character card layout changes; slot positions are prefab data | Unconfirmed — no equipment slot count found on disk (Q-01) |
| A-05 | Six product tiles per carousel page suits a phone screen | Page size constant changes; no structural impact | Unconfirmed |
| A-06 | A 200 ms slide-in is an acceptable card animation duration | Tuning only; one serialised field | Unconfirmed |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Dynamic state is read through `IPlayerStateProvider` with a mock implementation | Waiting for T00005; reading a static singleton directly | Lets the whole card layer be built, tested and reviewed before the packet bridge exists, and gives T00005 one interface to satisfy rather than five call sites to rewrite |
| D-02 | The inventory grid recycles a fixed cell pool rather than instantiating per item | One `ItemSlot` per bag slot; Unity's `ScrollRect` with all children present | `mobile-game.md` §2.D bans runtime `Instantiate` on hot paths; a 200-slot bag would blow the frame budget and the draw-call target |
| D-03 | Cards are a stack with one focused card, not simultaneous floating windows | Reproducing the desktop multi-window model | `mobile-game.md` §2.B requires card overlays replacing window clutter; overlapping windows cannot fit a 400 px-wide safe area |
| D-04 | The HUD lives outside the card stack's canvas group and stays visible | Hiding the HUD when a card opens | Resources must stay readable during combat while a card is open; it is also what Flow 4 step 2 requires |
| D-05 | Item icons render from a single shared placeholder sprite until artwork extraction is assigned | Blocking the ticket on icon extraction; inventing an icon pipeline here; adding an icon column to T00001's `ItemDef` | Icon extraction from `data.saf` belongs to no ticket yet (Q-03), and T00001's `ItemDef` carries no icon column, which §14 forbids this ticket from adding; the placeholder keeps the layout and tests honest, and swapping the sprite source later touches one method |
| D-06 | Purchases, equip, unequip and item use are excluded | Including a purchase flow against a mock | Every one of those is a server transaction under `mobile-game.md` §2.C; mocking them would produce throwaway code and a misleading UI |
| D-07 | Slot counts are **server-supplied at runtime, never a client constant**: the cards render whatever `IPlayerStateProvider` reports | Hardcoding a bag size, an equipment count or a page count; blocking on the number | Resolves Q-01. The authoritative store is `PS_GameData.dbo.CharItems`, whose `Slot` column was confirmed in `Database/PS_GameData.bak` alongside `SlotMax`, `SlotCnt`, `BankSlot` and `CharSlots`. **No slot-count key exists in `Bin/Config/` or `Bin/Data/ServerConfig.ini`** (which carries only `EnchantCap`, `LevelCap`, `RewardBar`, `Roulette`), so the ceiling is enforced inside `ps_game.exe` and is not readable from configuration. The exact numbers become observable once the databases are restored (T00005 D-13) or when T00005 parses the inventory packet; neither is needed here, because D-02's recycling grid already sizes itself from the provider. A-03 and A-04 stand as layout defaults, not as limits |
| D-08 | No further legacy window becomes a card in this ticket | Absorbing quest, guild, options, sub, minimap, map board or chat here | Resolves Q-02. Each is a distinct data source and a distinct server conversation; folding any of them in would widen a Done ticket. They stay in section 4 Not Included, one future ticket each |
| D-09 | UI item and product icon extraction is **a new ticket**, built on T00004's extractor `--filter` (T00004 D-08), not an amendment to T00004 | Amending T00004, which `task.md` recommended while T00004 was still Draft; opening an icon pipeline inside T00003 | Resolves Q-03. T00004 is **Done and merged** (PR #7, `52672ef` on `main`), and its own section 4 Not Included plus Q-04 already defer icons to a separate ticket. Reopening a closed, merged ticket to add a deliverable is worse than allocating the next number. The mapping convention is still open for whoever takes it: spec v1.1 removed the non-existent `ItemDef.Icon` column, so the new ticket must first establish how an item resolves to a texture. D-05's placeholder holds until then |
| D-10 | The Reward bar and Roulette get no card here, and their enabled state is a **server-reported** value, not a client setting | Reading `ServerConfig.ini` from the client; building the cards speculatively | Resolves Q-04. `Server Files/PSM_Client/Bin/Data/ServerConfig.ini` sets `RewardBar=1` and `Roulette=1` **server-side**; the client has no access to that file and must be told. That makes it a T00005 packet concern first and a card ticket second, so it stays in section 4 Not Included |
| D-11 | R00001 changed `StatusHud.cs` and `CardPalette.cs` after this ticket closed; T00003's spec stands as the record of what it shipped, not as the current description of those two files | Rewriting T00003's sections to match R00001; leaving the drift unrecorded | Recorded 2026-10-31. R00001 (merged PR #6, `cbaf953`) added the classic-Shaiya top HUD — portrait, level, target frame, minimap, top-right menu — and orientation poses to `StatusHud`, and top-HUD tokens and label surfaces to `CardPalette` (R00001 summary section 3). The four cards, `ItemSlot`, the card stack and `IPlayerStateProvider` are untouched, so every other part of this spec still describes shipped code |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| ~~Q-01~~ | ~~How many inventory, equipment and bag-page slots does this build use?~~ | -- | Resolved 2026-10-31 -- **D-07**: server-supplied at runtime; authoritative store named, count deliberately not pinned |
| ~~Q-02~~ | ~~Which other legacy windows become cards?~~ | -- | Resolved 2026-10-31 -- **D-08**: none here; one future ticket each |
| ~~Q-03~~ | ~~Who extracts item and product icon artwork?~~ | -- | Resolved 2026-10-31 -- **D-09**: a new ticket on T00004's extractor, not a T00004 amendment |
| ~~Q-04~~ | ~~Do the Reward bar and Roulette need cards?~~ | -- | Resolved 2026-10-31 -- **D-10**: no card here; the enabled state is server-reported |

**None open.** Q-01 and Q-04 were answered from the server files in this repository; Q-02 and Q-03 were scope decisions. Q-01 is answered in the sense that mattered -- *where the number lives and who supplies it* -- not by a number, which cannot be read from any file here and which D-02's recycling grid does not need.

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.1 | 2026-10-31 | Minor | R00001 supersession recorded as D-11: `StatusHud.cs` and `CardPalette.cs` gained the top HUD and its tokens after this ticket closed | R00001 merged 2026-10-31 (PR #6). Minor: nothing is required of T00003, which stays Approved with plan Done; the entry keeps a reader from treating this spec as current for those two files | 15 |
| 1.1 | 2026-10-31 | Minor | Q-01 to Q-04 resolved into D-07 to D-10: slot counts are server-supplied (D-07), no further legacy cards (D-08), icon extraction becomes a new ticket on T00004's extractor rather than a T00004 amendment (D-09), Reward bar and Roulette stay out with a server-reported enabled state (D-10) | Ticket owner instructed the open questions be decided (2026-10-31). Minor: no FR, AC, task or built behaviour changes -- each decision records what the shipped code already does, and D-09 only re-points a follow-up that T00004 closing made stale | 15 |
| 1.1 | 2026-10-27 | Minor | Review findings recorded — /webkit-fix T00003 --code-review (run v2): #4–#8 fixed | Slot selection refresh, inspector dismissal on unpopulated equipment, dead code pruning, and CanvasMetrics non-positive dimension guard | §14 |
| 1.1 | 2026-10-26 | Minor | Review findings recorded — /webkit-fix T00003 --design-review (run v1): #1, #2, #3 fixed; #4 open | Keeps the dp sizing contract and the contrast rule with the spec, so the review needs no re-run | §14 |
| 1.1 | 2026-10-26 | Major | AC-18, SC-03 and NFR-02 relaxed from "0 B GC allocation" to a measured budget: `ResourceBar`'s own formatting 0 B, end-to-end HUD update ≤ 192 B | Approved requirement change (verify v2 Finding #9, Case 2). A literal 0 B is unreachable: every text-setting API in `com.unity.ugui` 2.6.0 allocates on each call, measured with `Is.Not.AllocatingGCMemory()`. The measured floor is 129 B per update across the three bars (123 B via a plain string assignment), i.e. ~7.5 KB/s at 60 fps in the worst case where every frame changes — and the bar short-circuits unchanged values, so that worst case is not the normal one. FR-05's behaviour is unchanged; only the measurable target moved | §2 (SC-03), §6 (FR-05), §7 (NFR-02), §10 (AC-18), §12, §14 |
| 1.0 | 2026-10-26 | Minor | Review findings recorded — /webkit-fix T00003 --verify (run v2): #1–#8 and #10 fixed, #9 open | Keeps the rules the fixes established with the spec, so the review needs no re-run | §14 |
| 1.0 | 2026-10-26 | Minor | Corrected three references to columns T00001's reused model does not have: `ItemDef.Icon`, the `Resist` / `Weight` item stats, and the `product_defs` `ItemType` + `ItemTypeID` composite key | Spec error found by verify run v2 (Case 1) — all three were impossible to implement while §14 forbids changing `Assets/Scripts/Data/**`; corrected to the `Attrib` / `Quality` columns and the single `ItemId` the model actually carries | §4, §6 (FR-03, FR-04), §8, §10 (AC-10), §14, §15 (D-05) |
| 1.0 | 2026-10-25 | Minor | Review findings recorded — /webkit-fix T00003 --code-review (run v1): #1–#3 | Code quality fixes for animation drift, non-throwing lookups, and formatter deduplication | §14 |
| 1.0 | 2026-10-25 | Initial | Created specification | — | All |
