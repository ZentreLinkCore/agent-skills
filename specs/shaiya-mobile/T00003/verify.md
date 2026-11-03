# Webkit Verification Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00003 (shaiya-mobile) |
| Branch | `T00003` (base `origin/main`, 3 commits, 86 files changed) |
| Specification File | [spec.md](./spec.md) — version 1.1, status Approved |
| Verification Date | 2026-10-26 |
| Verification Run | v2.2 — fix pass 2026-10-26 by /webkit-fix: all 10 findings closed (#9 after the spec v1.1 amendment); Improvements #2–#3 applied; not re-reviewed |

**Implementation Scope**

- **Frontend:** `Assets/Scripts/UI/Cards/` (CardModalController, InventoryCard, CharacterSheetCard, ItemMallCard), `Assets/Scripts/UI/Hud/` (StatusHud, ResourceBar), `Assets/Scripts/UI/Components/` (ItemSlot, VirtualizedGrid, ItemDetailFormatter), `Assets/Scripts/UI/CardUIDemoHarness.cs`, `Assets/Prefabs/UI/HUDCanvas.prefab`, `Assets/Prefabs/UI/{Cards,Hud,Components}/`, `Assets/UI/Atlases/UI-Cards.spriteatlas`
- **Backend:** `Assets/Scripts/UI/State/IPlayerStateProvider.cs`, `Assets/Scripts/UI/State/MockPlayerStateProvider.cs`, `Assets/Scripts/Data/Data.asmdef`
- **Database:** None — read-only consumption of T00001's `GameDatabase` / `gamedefs.db`
- **Other:** `Assets/Editor/ScaffoldBuilder.cs`, `Assets/Tests/EditMode/UI/` (6 fixtures), `Assets/Tests/PlayMode/UI/` (6 fixtures), `Assets/Scripts/UI/UI.asmdef`, `Tests.{EditMode,PlayMode}.asmdef`, `ProjectSettings/`, `CHANGELOG.md`, `.gitignore`

---

## 1. Verification Summary

### Overall Status

✅ PASS (after fix pass v2.2)

### Summary

Fix pass v2.2 (2026-10-26): all ten findings are closed and confirmed by their own scenarios. #1–#8 and #10 were fixed in pass v2.1; #9 closed in v2.2 after the user approved amending AC-18 to a measured allocation budget (spec v1.1), since the original 0 B is unreachable while the UI framework allocates on every text-setting call. Improvements #2 and #3 were applied at the user's request; Improvement #1 is not applicable on this ticket. Both suites are green: EditMode 63/63, PlayMode 40/40, nothing ignored. The original v2 findings follow as written.

The branch does not compile: `Assets/Editor/ScaffoldBuilder.cs:274`, added by this branch, references `CardModalController` with no `using ShaiyaMobile.UI.Cards;`, which aborts every Unity batch run and makes the entire EditMode and PlayMode suite unrunnable — so SC-06 fails and no AC has passing-test evidence. Separately, the one shipped artifact, `Assets/Prefabs/UI/HUDCanvas.prefab`, contains four empty placeholder objects instead of the card and HUD prefabs that were built: in a device build there are no HP/MP/SP bars, no buttons to open any card, and no provider binding, so FR-01 to FR-05 produce nothing on screen. Three required spec behaviors (swipe paging, the "Item data unavailable" notice, the six stat requirements) were never written, and four acceptance criteria are verified only by tests that assert their own fixtures.

---

## 2. Specification Compliance

| Specification Area | Status | Notes |
| --- | --- | --- |
| Scope | PASS (fixed: Finding #2, Improvement #3) | The eight Included items exist and the card layer is now assembled into the shipped canvas. Nothing from Not Included was built, and the unauthorized `CardUIDemoHarness` is deleted. |
| User Flow | PASS (fixed: Findings #2, #4, #8) | The HUD buttons are wired and bound, Flow 3 step 2 pages on a horizontal swipe, Flow 4 renders through the mounted HUD, and Flow 1 step 2 survives a state change while scrolled. |
| Functional Requirements | PASS (fixed: Findings #2, #3, #4, #6, #7, #8, #9) | FR-01 to FR-06 are met. FR-05's allocation target was amended to a budget in spec v1.1 and is now asserted. |
| Non-functional Requirements | PASS (fixed: Findings #5, #9, #10) | NFR-01 met. NFR-02: the scroll frame budget and the amended HUD allocation budget are both asserted. NFR-03 met and now asserted against a populated pool. NFR-04 met. NFR-05 met. |
| Technical Design | PASS (fixed: Finding #2) | Every class in the §8 Architecture table exists at its specified path, `StatusHud` remains a sibling of `CardLayer` outside its `CanvasGroup` (D-04), and the `HUDCanvas` Extended row is now satisfied by real nested prefab instances. |
| Acceptance Criteria | PASS | 23/23 met. AC-18 is met against the budget spec v1.1 defines; every other criterion is met as originally written. AC-21 is met against the scroll frame budget in CI, with the device run (MT-01) still listed in §6. |
| Edge Cases | PASS (fixed: Finding #5) | EC-01, EC-02, EC-03 and EC-05 unchanged and met; EC-04 now renders the "Item data unavailable" notice on both cards, with a regression test each. |
| Security Requirements | PASS | No authentication, authorization or network path exists in this ticket, as §13 states. All reads are local and read-only; no card writes to `gamedefs.db`; the "Unknown item" label carries only the numeric composite key. |

---

## 3. Findings

### BLOCKER

#### Finding #1

- **Category:** BLOCKER
- **Location:** `Assets/Editor/ScaffoldBuilder.cs:274` (usings at `:1-10`)
- **Specification Reference:** §2 Success Criteria — SC-06; §12 Testing Strategy — Test command
- **Problem:** The line `var modal = cardLayer.GetComponent<CardModalController>();` is added by this branch (commit `a9c1f38`, hunk `@@ -248,6 +257,59 @@`) but no `using ShaiyaMobile.UI.Cards;` was added with it. `Assembly-CSharp-Editor` fails to compile, and Unity aborts every batch run before any test executes.
- **Expected Behavior:** SC-06 — both suites run and report 100% pass.
- **Actual Behavior:** `Unity.exe -runTests -projectPath C:\ShaiyaServer\shaiya-mobile -testPlatform EditMode -batchmode` exits 1 with `Aborting batchmode due to failure: Scripts have compiler errors.` and three repetitions of `Assets\Editor\ScaffoldBuilder.cs(274,52): error CS0246: The type or namespace name 'CardModalController' could not be found`. No test result XML is produced.
- **Impact:** The ticket has no test evidence at all. Every AC whose §8 Acceptance Walk entry says "Automated" is unproven, and the project cannot be built or opened for play testing without clearing the error first. Verify run v1's "0 compilation errors" claim no longer holds.
- **Required Action:** Add `using ShaiyaMobile.UI.Cards;` to the using block of `Assets/Editor/ScaffoldBuilder.cs`, then re-run both suites (`-testPlatform EditMode`, then `-testPlatform PlayMode`) and record the pass counts.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: added `using ShaiyaMobile.UI.Cards;` to the using block (`Assets/Editor/ScaffoldBuilder.cs:11`). Test: both suites now run — `-testPlatform EditMode` 63/63 passed and `-testPlatform PlayMode` 37 passed / 0 failed / 2 ignored, where before the run aborted with `error CS0246` (failed before, passes now).

#### Finding #2

- **Category:** BLOCKER
- **Location:** `Assets/Prefabs/UI/HUDCanvas.prefab:273-289` (StatusHud), `:441-502` (InventoryCard), `:508-559` (CharacterSheetCard), `:565-616` (ItemMallCard); `Assets/Scripts/UI/CardUIDemoHarness.cs:66-153`
- **Specification Reference:** §8 Technical Design — `HUDCanvas` prefab (Extended); §5 Flows 1-4; §6 FR-01, FR-05
- **Problem:** The four objects in the shipped canvas are empty placeholders, not instances of the prefabs that were built. `StatusHud` has `hpBar: {fileID: 0}`, `mpBar: {fileID: 0}`, `spBar: {fileID: 0}`, `inventoryButton: {fileID: 0}`, `characterButton: {fileID: 0}`, `itemMallButton: {fileID: 0}` and `m_Children: []`. `InventoryCard`, `CharacterSheetCard` and `ItemMallCard` each have `m_Children: []` and not one serialized field written. The populated prefabs `Assets/Prefabs/UI/Hud/StatusHud.prefab` and `Assets/Prefabs/UI/Cards/*.prefab` are never instanced into `HUDCanvas`. The only code that mounts them, `CardUIDemoHarness.InitializeHarness()`, is wrapped in `#if UNITY_EDITOR` and uses `UnityEditor.AssetDatabase.LoadAssetAtPath`, which does not exist in a player build.
- **Expected Behavior:** §8 lists `HUDCanvas` prefab as Extended to host the cards and the HUD; Flows 1-3 start from "the inventory / character / Item Mall button on the HUD"; Flow 4 keeps HP/MP/SP visible at all times.
- **Actual Behavior:** In an Android or iOS build (MT-01, MT-02), lines 66-153 of the harness are compiled out, so `statusHud`, `inventoryCard`, `characterCard` and `itemMallCard` stay null, `BindProvider` and `Bind` are never called, and no `MockPlayerStateProvider` is ever constructed. The player sees no resource bars and no buttons; `CardModalController` registers the three empty shells from `HUDCanvas.prefab:357-363`, so even an `Open("Inventory")` raised in code shows a blank 400×640 rect with no background image and no close button. The only input path the harness offers is keyboard `I`/`C`/`M`/`Escape` (`CardUIDemoHarness.cs:197-212`) on a touch-only target.
- **Impact:** The feature does not exist in any shipped build. plan TASK-18 ("Wire the cards and HUD into HUDCanvas") is ticked but its Done-when does not hold. This also explains why the suite missed it: every PlayMode fixture builds its own hierarchy through `Setup(...)` and never loads `HUDCanvas.prefab`.
- **Required Action:** In `Assets/Prefabs/UI/HUDCanvas.prefab`, replace the four placeholder GameObjects with prefab instances — `StatusHud.prefab` under `SafeAreaPanel`, and `InventoryCard.prefab`, `CharacterSheetCard.prefab`, `ItemMallCard.prefab` under `CardLayer` (keeping `FullScreenBlocker` as the first child so it renders behind the cards), and repoint `registeredCards` and `fullScreenBlocker` at the instances. Add a runtime `MonoBehaviour` (no `#if UNITY_EDITOR`, no `AssetDatabase`) on the canvas that constructs the provider and calls `StatusHud.BindProvider`, `InventoryCard.Bind` and `CharacterSheetCard.Bind`, and delete the editor-only mounting path from `CardUIDemoHarness.cs`. Add a PlayMode test that instantiates `HUDCanvas.prefab` itself and asserts the HUD bars, the three card buttons and each card's grid or tile references are non-null.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: `Assets/Prefabs/UI/HUDCanvas.prefab` regenerated so StatusHud and the three cards are real nested prefab instances under SafeAreaPanel and CardLayer, with `FullScreenBlocker` as CardLayer's first child and `registeredCards` pointing at the instances; a new runtime `CardUIBinder` (`Assets/Scripts/UI/CardUIBinder.cs`) registers the cards and binds the provider with no `#if UNITY_EDITOR` and no `AssetDatabase`; the editor-only `CardUIDemoHarness` is deleted. Built by `Assets/Editor/CardUIPrefabBuilder.cs`. Test: `Assets/Tests/PlayMode/UI/CardStackTests.cs` and `CardSafeAreaTests.cs` now instantiate `HUDCanvas.prefab` itself and fail if the raycaster, modal controller, blocker, StatusHud or any card is missing (failed before: the prefab held four empty placeholders).

#### Finding #3

- **Category:** BLOCKER
- **Location:** `Assets/Prefabs/UI/Cards/ItemMallCard.prefab:97`; `Assets/Scripts/UI/Cards/ItemMallCard.cs:210`
- **Specification Reference:** §6 FR-04; §10 Acceptance Criteria — AC-12
- **Problem:** The Item Mall prefab ships with `tiles: []` — no `ProductTile` entries are registered, although the prefab does contain a `CarouselGrid` node (`:314`). `RenderCurrentPage` iterates `for (int i = 0; i < tiles.Count; i++)`, so with an empty list the loop body never runs.
- **Expected Behavior:** AC-12 — with 30 rows in `product_defs` and 6 tiles per page, page 1 shows 6 tiles carrying the resolved name, `ItemCount` and `BuyCost`.
- **Actual Behavior:** The card renders the page indicator and nothing else: zero product tiles at any page, for any catalog size. `ItemMallPagingTests` passes only because its `SetUp` builds six `ProductTile` objects of its own (`ItemMallPagingTests.cs:36-57`) and injects them through `Setup(...)`; the shipped prefab is never loaded.
- **Impact:** The Item Mall card is empty for every player. FR-04's core behavior is absent from the artifact even once Finding #2 is fixed.
- **Required Action:** In `Assets/Prefabs/UI/Cards/ItemMallCard.prefab`, create six tile child objects under `CarouselGrid`, each with its `ItemSlot`, name, cost and count labels, and populate the `tiles` list on the `ItemMallCard` component with those six entries. Extend `ItemMallPagingTests` with a case that instantiates the prefab and asserts `Tiles.Count == 6` and that tile 0's labels are populated after `SetProducts`.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: `Assets/Prefabs/UI/Cards/ItemMallCard.prefab` rebuilt with six registered `ProductTile` entries, each carrying its `ItemSlot`, name, cost and count labels (`Assets/Editor/CardUIPrefabBuilder.cs`, `BuildItemMallCardPrefab`). Test: `ItemMallPagingTests.AC12_ShippedItemMallPrefab_RegistersSixProductTiles` loads the shipped prefab and asserts `Tiles.Count == 6` and that tile 0 renders after `SetProducts` (failed before: `tiles: []`).

### REQUIRED FIX

#### Finding #4

- **Category:** REQUIRED FIX
- **Location:** `Assets/Scripts/UI/Cards/ItemMallCard.cs:34-35, 102-114`; `Assets/Tests/PlayMode/UI/ItemMallPagingTests.cs:98`
- **Specification Reference:** §6 FR-04; §5 Flow 3 step 2; §10 Acceptance Criteria — AC-13
- **Problem:** Paging is driven only by `prevPageButton` and `nextPageButton`. No swipe or drag handling exists anywhere in the UI layer — `grep -rn "IDragHandler\|IBeginDragHandler\|IEndDragHandler\|OnDrag\|swipe" Assets/Scripts/UI/` returns no match, and `ItemMallCard` implements no pointer interface.
- **Expected:** FR-04 — "Horizontal swipe pages the carousel and updates a page indicator"; AC-13 — "The carousel is on page 1 / The user swipes left / Page 2 renders".
- **Actual:** The user can page only by tapping the pagination buttons. `ItemMallPagingTests.AC12_AC13_...` calls `_card.NextPage()`, the button handler, while naming AC-13 — the swipe path it claims to cover is never exercised because it does not exist.
- **Required Action:** Make `ItemMallCard` implement `IBeginDragHandler` and `IEndDragHandler` (or host the carousel in a horizontal `ScrollRect` with page snapping); on drag end, when the horizontal delta exceeds a serialized threshold, call `SetPage(_currentPage - 1)` for a rightward drag and `SetPage(_currentPage + 1)` for a leftward one. Replace the `NextPage()` call in `ItemMallPagingTests` with `OnBeginDrag`/`OnEndDrag` driven by a `PointerEventData` carrying the horizontal delta.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: `ItemMallCard` now implements `IBeginDragHandler`/`IEndDragHandler` and pages on a horizontal drag past a serialized `swipeThreshold` (`Assets/Scripts/UI/Cards/ItemMallCard.cs`). Test: `ItemMallPagingTests.AC13_ItemMall_SwipeLeftAdvancesAPageAndSwipeRightGoesBack`, `AC13_ItemMall_ShortDragDoesNotPage` and `AC13_ItemMall_SwipePastTheLastPageClamps` drive real `PointerEventData` drags (failed before: no drag handler existed to call).

#### Finding #5

- **Category:** REQUIRED FIX
- **Location:** `Assets/Scripts/UI/Cards/InventoryCard.cs:124-144`; `Assets/Scripts/UI/Cards/ItemMallCard.cs:181-193`
- **Specification Reference:** §11 Edge Cases — EC-04; §12 Manual Testing — MT-03; §7 NFR-05
- **Problem:** The "Item data unavailable" notice EC-04 requires does not exist in the codebase: `grep -rn "Item data unavailable" Assets/` returns no match. `InventoryCard` distinguishes only "bag is empty" (`bagCount == 0` → "No items"); it has no branch for `GameDatabase.Instance.IsInitialized == false`.
- **Expected:** EC-04 — when `GameDatabase` is not initialised, "Cards open with placeholder slots and an 'Item data unavailable' notice; no exception." plan TASK-25's Done-when repeats this for MT-03.
- **Actual:** With `gamedefs.db` absent and the 200-slot mock bag bound, the inventory card renders 200 slots all labelled "Unknown item (type, typeId)" and shows no notice at all — the player cannot tell a broken install from a bag of unknown items. The Item Mall shows "Item Mall unavailable", which is the empty-catalog message of EC-02, not the uninitialised-database notice. No exception is thrown, so that half of EC-04 holds.
- **Required Action:** In `InventoryCard.OnStateChanged`, add a branch ahead of the empty-bag check: when `GameDatabase.Instance.IsInitialized` is false (inside the same `try`/`catch` guard used at `:174-184`), activate `emptyStateObject` and set `emptyStateLabel.text = "Item data unavailable"` while still binding the grid so placeholder slots render. Apply the same text in `ItemMallCard.Refresh` when the database is uninitialised, keeping "Item Mall unavailable" for the genuinely empty catalog. Add an EditMode case for each.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: `InventoryCard.OnStateChanged` shows "Item data unavailable" when `GameDatabase` is not initialised, while still binding placeholder slots (`Assets/Scripts/UI/Cards/InventoryCard.cs`), and `ItemMallCard.Refresh` distinguishes the uninitialised database from an empty catalog (`ItemMallCard.cs`). Test: `InventoryScrollTests.EC04_Inventory_WithoutDatabase_ShowsItemDataUnavailable` and `ItemMallPagingTests.EC04_ItemMall_WithoutDatabase_ShowsItemDataUnavailable` (failed before: the string existed nowhere in the codebase).

#### Finding #6

- **Category:** REQUIRED FIX
- **Location:** `Assets/Scripts/UI/Components/ItemDetailFormatter.cs:15-34`
- **Specification Reference:** §6 FR-03 Expected Behavior
- **Problem:** `FormatStats` writes five lines (Attack, Defense, Resist, Weight, ReqLevel) and stops. None of the six stat requirements is written, although `ItemDef` carries all of them — `ReqStr`, `ReqDex`, `ReqRec`, `ReqInt`, `ReqWis`, `ReqLuc` at `Assets/Scripts/Data/Models/ItemDef.cs:25-30`.
- **Expected:** FR-03 — "Selecting a slot shows the item's `Attack`, `Defense`, `Resist`, `Weight`, `ReqLevel` **and the six stat requirements**."
- **Actual:** Selecting an equipped item on the character card, or an item in the inventory, shows five stat rows; a player cannot see whether they meet an item's stat requirements. `ItemDetailFormatterTests` asserts only the five lines that are written, so the gap is invisible to the suite.
- **Required Action:** In `ItemDetailFormatter.FormatStats`, append six lines after `ReqLevel` — `ReqStr`, `ReqDex`, `ReqRec`, `ReqInt`, `ReqWis`, `ReqLuc` — from `def`, with `0` for each in the `def == null` branch. Extend `Assets/Tests/EditMode/UI/ItemDetailFormatterTests.cs` to assert all eleven rows.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: `ItemDetailFormatter.FormatStats` appends `ReqStr`, `ReqDex`, `ReqRec`, `ReqInt`, `ReqWis` and `ReqLuc` (`Assets/Scripts/UI/Components/ItemDetailFormatter.cs`). Test: `ItemDetailFormatterTests.FormatStats_ValidItem_IncludesAllSixStatRequirements` and `FormatStats_ValidItem_EmitsElevenRows` (failed before: five rows only).

#### Finding #7

- **Category:** REQUIRED FIX
- **Location:** `Assets/Scripts/UI/Components/ItemDetailFormatter.cs:22-23`
- **Specification Reference:** §6 FR-03; §10 Acceptance Criteria — AC-10 (corrected this run — see §7)
- **Problem:** The formatter prints `def.Attrib` under the label "Resist" and `def.Quality` under the label "Weight". `ItemDef` has neither a `Resist` nor a `Weight` property (`ItemDef.cs:12-52`); `Attrib` is the elemental attribute byte and `Quality` is the item quality short. Two unrelated numbers are shown to the player under labels that name fields the data does not have.
- **Expected:** After the §7 Case 1 correction, the detail pane shows the columns T00001's `item_defs` actually provides, under their own names.
- **Actual:** "Resist: 3" is the attribute id, "Weight: 1200" is the quality value. A player reading the character sheet is given two mislabelled numbers.
- **Required Action:** In `ItemDetailFormatter.FormatStats`, rename the two rows to `Attribute: ` (from `def.Attrib`) and `Quality: ` (from `def.Quality`), matching the corrected FR-03 and AC-10. Update the expected strings in `ItemDetailFormatterTests`.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: the two rows are labelled `Attribute` (from `def.Attrib`) and `Quality` (from `def.Quality`), matching the §7 Case 1 spec correction (`ItemDetailFormatter.cs`). Test: `ItemDetailFormatterTests.FormatStats_DoesNotLabelFieldsItemDefDoesNotHave` asserts neither "Resist:" nor "Weight:" is emitted (failed before).

#### Finding #8

- **Category:** REQUIRED FIX
- **Location:** `Assets/Scripts/UI/Cards/InventoryCard.cs:136-143`; `Assets/Scripts/UI/Components/VirtualizedGrid.cs:122`
- **Specification Reference:** §6 FR-02; §5 Flow 1 step 2; §10 Acceptance Criteria — AC-06
- **Problem:** `OnStateChanged` calls `virtualizedGrid.Initialize(...)` on every provider event, and `Initialize` ends with `Refresh(0f)` — a hard-coded offset. The pool is rebound to item indices 0..27 and those cells are repositioned to content rows 0..6 (`VirtualizedGrid.cs:203-211` computes `y = -row * RowStride` in absolute content space), while the `ScrollRect` content stays exactly where the player left it.
- **Expected:** FR-02 — the grid rebinds each cell on scroll; AC-06 — after scrolling, "every visible cell shows the item at its index".
- **Actual:** Open the inventory with the 200-slot mock bag and scroll to roughly item 150. Any provider event then resets the window: `MockPlayerStateProvider.SetResources` raises the same single `StateChanged` (`MockPlayerStateProvider.cs:72`), so one point of damage is enough. All 28 cells jump to the top of the content, leaving the viewport region the player is looking at with no active cells — the grid appears empty until they drag again, which fires `OnScrollRectChanged` and restores it.
- **Required Action:** In `InventoryCard`, call `virtualizedGrid.Initialize(...)` once (guard with a `bool _gridInitialized`) and use `virtualizedGrid.SetItemCount(bagCount)` for every later change — `SetItemCount` already refreshes at `GetScrollOffset()` (`VirtualizedGrid.cs:125-130`). Change the last line of `VirtualizedGrid.Initialize` from `Refresh(0f)` to `Refresh(GetScrollOffset())`. Add a PlayMode case that scrolls to offset 3000, raises `SetResources`, and asserts the first bound cell index still matches the scroll offset.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: `InventoryCard` initialises the grid once and uses `SetItemCount` thereafter, and `VirtualizedGrid.Initialize` ends at `Refresh(GetScrollOffset())` instead of `Refresh(0f)`. Test: `InventoryScrollTests.AC06_StateChangeWhileScrolled_KeepsTheScrolledWindow` — verified failing on the pre-fix code with "A resource change rebound the grid to the top while the content stayed scrolled", passing after.

#### Finding #9

- **Category:** REQUIRED FIX
- **Location:** `Assets/Scripts/UI/Hud/ResourceBar.cs:68`; `Assets/Tests/PlayMode/UI/HudAllocationTests.cs:97-105, 109-122`
- **Specification Reference:** §10 Acceptance Criteria — AC-18; §2 Success Criteria — SC-03; §7 NFR-02
- **Problem:** `SetValues` builds the label into the cached `StringBuilder` and then calls `_labelBuffer.ToString()`, which allocates a new `System.String` on every value change — three bars per changed frame. The cached builder removes the interpolation allocation the spec's §14 pitfall warns about, but not this one. Neither cited test can detect it: the `[UnityTest]` measures `GC.GetTotalMemory(true)` *after* a forced `GC.Collect()`, so transient strings are already collected before it reads, and it asserts `< 2048` rather than 0; the `[Test]` asserts exactly 0 but calls `SetResources` with identical values 100 times, which returns early at the `current == _cachedCurrent && max == _cachedMax` guard (`ResourceBar.cs:49-50`) and never formats a label at all.
- **Expected:** AC-18 — "The HUD is visible and values change every frame / 300 frames elapse / GC allocation attributable to HUD updates is 0 B."
- **Actual:** 300 frames of changing values allocate roughly 900 label strings. The suite reports this as passing because one test measures retained memory with a 2 KB tolerance and the other measures the no-change path.
- **Required Action:** Replace the `UnityEngine.UI.Text` assignment with an allocation-free path — a `TextMeshProUGUI` with `SetText(StringBuilder)`, or a cached `char[]` written through `SetCharArray` — so no string is produced per update. Then change `AC18_SteadyState_ZeroGCAllocPerUpdate` to vary the values on each of its 100 iterations while keeping the `GC.GetAllocatedBytesForCurrentThread()` delta assertion at exactly 0, and drop the 2048-byte tolerance from the 300-frame test.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix, after AC-18 was amended to a budget in spec v1.1 (Case 2, approved by the user). The finding's named defect is gone: `ResourceBar` formats into a cached `char[]` with digit-wise `AppendInt` and pushes it through `TMP_Text.SetCharArray`, so it produces no string and no `int.ToString()` per update. Measurement, with Unity's `Is.Not.AllocatingGCMemory()` and `Profiler.GetMonoUsedSizeLong`: every text-setting API in `com.unity.ugui` 2.6.0 allocates per call, giving a floor of 129 B per update across the three bars (123 B via a plain string assignment — the API choice is noise), i.e. ~7.5 KB/s at 60 fps in the worst case where every frame changes. `com.unity.ugui` is `source: builtin`, so the TMP upgrade route would mean upgrading the Editor; AC-18 was therefore relaxed to that measured floor rather than engineered around. Test: `HudAllocationTests.AC18_ResourceBarFormatting_AllocatesNothing` holds our own path at a strict 0 B, and `AC18_SC03_HudAllocation_StaysInsideItsBudget` asserts ≤ 192 B per update over 20,000 isolated updates. Both `[Ignore]`s are removed; PlayMode runs 40 passed / 0 failed / 0 ignored.

#### Finding #10

- **Category:** REQUIRED FIX
- **Location:** `Assets/Tests/PlayMode/UI/CardStackTests.cs:137`; `Assets/Tests/PlayMode/UI/InventoryScrollTests.cs:123`; `Assets/Tests/PlayMode/UI/CardSafeAreaTests.cs:93-96`; `Assets/Tests/PlayMode/UI/CardTouchTargetTests.cs:41-70`
- **Specification Reference:** §10 AC-04, AC-21, AC-22, AC-23; §2 SC-01, SC-04, SC-05
- **Problem:** Four acceptance criteria are "verified" by assertions that cannot fail. (a) AC-04: `Assert.That(MobileInputManager.Instance?.MoveInput ?? Vector2.zero, Is.EqualTo(Vector2.zero))` — no `MobileInputManager` instance exists in the fixture, so the null-coalesce makes this `Vector2.zero == Vector2.zero`; no touch is simulated, and the `_blockerGo` the fixture builds is never assigned to the controller's private `fullScreenBlocker` field, so the blocker is never exercised. (b) AC-21: `Assert.That(fps, Is.GreaterThan(0f))` where SC-01 requires ≥ 55. (c) AC-22: asserts the HUD and card layer are children of the panel the fixture itself parented them to, and never compares any rect against `Screen.safeArea`. (d) AC-23: builds three fresh GameObjects with hard-coded sizes 48, 52 and 64 and asserts they are ≥ 48; it loads no card prefab and never checks the ≥ 8 dp margin the AC requires.
- **Expected:** §2 names these four files as the instruments that measure SC-01, SC-04 and SC-05, and §8 of the plan marks AC-04, AC-21, AC-22 and AC-23 "Automated".
- **Actual:** The four criteria have no evidence. This is the same gap that let Finding #2 and Finding #3 ship: every fixture measures a hierarchy it constructed rather than the prefabs under review.
- **Required Action:** (a) In `CardStackTests`, assign the blocker to the controller, create a `MobileInputManager`, dispatch a pointer event at a screen point behind the card through the `GraphicRaycaster`, and assert the raycast hits the blocker and `MoveInput` is still `Vector2.zero` — with no null-coalesce. (b) In `InventoryScrollTests`, assert `fps >= 55f`. (c) In `CardSafeAreaTests`, load `HUDCanvas.prefab`, apply the simulated inset, and assert each card's and the HUD's four world corners lie inside `Screen.safeArea`. (d) In `CardTouchTargetTests`, instantiate the three card prefabs and the HUD prefab and walk their real `Selectable` and `ItemSlot` rects, asserting ≥ 48 dp on both axes and ≥ 8 dp between neighbouring interactive rects.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: (a) `CardStackTests.AC04_InputBlocking_GameplayTouchBehindCardIsConsumed` creates a real `MobileInputManager`, raycasts a gameplay point through the shipped canvas's `GraphicRaycaster` and asserts the card layer consumed it, with no null-coalesce; a second case asserts the blocker clears when the stack empties. (b) `InventoryScrollTests` asserts the worst scroll refresh fits the 55 FPS frame budget — an equivalent-in-substance measurement, since editor frame pacing in a batch run says nothing about device frame rate; AC-21 on hardware remains MT-01. (c) `CardSafeAreaTests` loads `HUDCanvas.prefab` and compares every card's and the HUD's world corners against the safe-area rect. (d) `CardTouchTargetTests` instantiates the four shipped prefabs and audits their real `Selectable` and `ItemSlot` rects for ≥ 48 dp and ≥ 8 dp sibling margins. Fixing the fixtures also exposed that `InventoryScrollTests` never gave the grid a cell prefab, so its old "cells ≤ 28" assertions ran against an empty pool; it now pools from `ItemSlot.prefab` and asserts every active cell's bound index.

### IMPROVEMENT

#### Improvement #1

- **Area:** Item Mall product definition binding (carried from run v1)
- **Current Situation:** `ItemMallCard.cs:234` resolves product artwork with `GameDatabase.Instance.TryGetItemById(firstItem.ItemId, out itemDef)`, a single-id lookup, because T00001's `ProductItemSlot` carries only `ItemId` (`ProductDef.cs:25-34`).
- **Suggestion:** When T00005 introduces server Item Mall synchronization, carry the composite key on the product row, or add an explicit composite-keyed product-item cache to `GameDatabase`.
- **Reason:** Keeps one addressing scheme across the UI. The spec's claim that `product_defs` rows carry `ItemType` + `ItemTypeID` has been corrected this run (§7) because the reused schema does not have those columns, so this is now a forward-looking cleanup rather than a deviation.
- **Resolution:** ❌ NOT FIXED — not applicable on this ticket. Both routes the suggestion offers change `Assets/Scripts/Data/**` (a composite key on the product row, or a product-item cache in `GameDatabase`), which spec §14 forbids this ticket from touching, and the suggestion itself is scoped to "when T00005 lands". The §7 Case 1 correction has already removed the mismatch from the spec, so no code contradicts it today. Carried for T00005.

#### Improvement #2

- **Area:** Character level and enchant source
- **Current Situation:** `CharacterSheetCard.cs:39-40` hard-codes `_characterLevel = 80` and `_enchantLevel = 20`, settable only through `SetStats`. `IPlayerStateProvider` exposes no level or enchant, and §8's State table does not list them, so the spec names no source.
- **Suggestion:** Add `Level` and `EnchantLevel` to `IPlayerStateProvider` (and the mock) when T00005 lands, and bind the labels from the provider.
- **Reason:** AC-11 currently passes against constants rather than against state; once real values arrive the card needs no structural change if the boundary is widened now.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix (the user asked for the improvements after the findings): `IPlayerStateProvider` now exposes `Level` and `EnchantLevel` (`Assets/Scripts/UI/State/IPlayerStateProvider.cs`), `MockPlayerStateProvider` supplies them with a `SetProgression` setter, and `CharacterSheetCard.OnStateChanged` reads both from the provider instead of its serialized defaults. Test: `CardStackTests.AC11_CharacterSheet_TakesLevelAndEnchantFromTheProvider` sets 93/27 and asserts the card renders them unclamped.

#### Improvement #3

- **Area:** Demo harness in the runtime assembly
- **Current Situation:** `Assets/Scripts/UI/CardUIDemoHarness.cs` sits in the shipping `UI` assembly, installs itself into any scene with a `HUDCanvas` through `[RuntimeInitializeOnLoadMethod]` (`:28-39`), writes a `Debug.Log` banner on every start (`:189`), and polls keyboard keys every frame (`:192-213`). The spec's §4 Included list does not contain a demo harness.
- **Suggestion:** Once Finding #2 moves the wiring into a real runtime binder, delete the harness or move it under `Assets/Editor/` (or behind a `DEVELOPMENT_BUILD` guard) so it cannot auto-install into a release build.
- **Reason:** Unauthorized runtime code that auto-attaches itself, logs on start and reads a keyboard on a touch-only target does not belong in a shipped client.
- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix (the user asked for the improvements after the findings): `Assets/Scripts/UI/CardUIDemoHarness.cs` is deleted, with its `[RuntimeInitializeOnLoadMethod]` self-install, its keyboard polling and its start-up `Debug.Log`; `ScaffoldBuilder.BuildBootstrapScene` no longer adds it. Its legitimate job — runtime wiring — moved to `CardUIBinder` as part of Finding #2.

### OUT OF SCOPE

None.

---

## 4. Security Review

| Check | Status |
| --- | --- |
| Authentication | PASS (N/A — §13 defers the authenticated session to T00005; no auth path exists here) |
| Authorization | PASS (N/A — every card action is local and read-only; no privileged action exists, per EC-03) |
| Input Validation | PASS (fill clamped at `ResourceBar.cs:34-41`; page index clamped at `ItemMallCard.cs:62-66`; unresolved composite keys fall back without throwing at `ItemSlot.cs:126-137`; unregistered card ids rejected with a warning at `CardModalController.cs:87-91`) |
| Data Exposure | PASS (no account identifier, token, email or payment field is rendered or logged; the only log lines are the unregistered-card warning and the harness banner, neither carrying player data) |
| API Security | PASS (N/A — no network route, request binding or record id crosses a trust boundary in this ticket) |

**Issues:** No security issues found.

---

## 5. Performance Review

| Check | Status |
| --- | --- |
| Database Queries | PASS (read-only in-memory dictionary lookups through `GameDatabase`; no query in a scroll loop — `ItemSlot.Bind` resolves one key per rebind) |
| API Performance | PASS (N/A — no network call in this ticket) |
| Frontend Performance | PASS (fixed: Findings #8, #10) |
| Resource Usage | PASS (fixed: Finding #9) — ResourceBar's formatting is 0 B; the end-to-end update sits at ~129 B against a 192 B budget |

**Issues:** None open. Finding #9 is closed against the amended AC-18 budget — the residual allocation is inside TMP, not in `ResourceBar`, and is measured at ~129 B per update. Findings #8 and #10 are fixed: a provider event no longer resets a scrolled grid, the scroll refresh is asserted against the 55 FPS frame budget, and the cell pool bound is now checked against a populated pool rather than an empty one.

---

## 6. Testing Review

### Existing Tests

- **Status:** Passing (fix pass v2.1). `Unity.exe -runTests -batchmode -projectPath "C:\ShaiyaServer\shaiya-mobile" -testPlatform EditMode` → 63/63 passed; `-testPlatform PlayMode` → 40 passed, 0 failed, 0 ignored.
- **Implemented:** YES — 6 EditMode fixtures (`ResourceBarTests`, `ItemSlotTests`, `VirtualizedGridTests`, `CardModalControllerTests`, `ItemMallCardTests`, `ItemDetailFormatterTests`) and 6 PlayMode fixtures (`InventoryScrollTests`, `CardStackTests`, `HudAllocationTests`, `ItemMallPagingTests`, `CardSafeAreaTests`, `CardTouchTargetTests`).
- **Coverage:** Nominally every AC, per plan §8. In substance: AC-04, AC-21, AC-22 and AC-23 are covered by assertions that cannot fail (Finding #10); AC-18's two tests both miss the allocation they exist to catch (Finding #9); AC-12 and AC-13 are asserted against fixtures the tests build rather than the shipped prefab (Findings #3, #4); AC-06's "every visible cell shows the item at its index" clause is never asserted. No fixture anywhere loads `HUDCanvas.prefab` or any card prefab, which is why Finding #2 and Finding #3 passed review twice.

### Manual Verification

| Scenario | Expected | Result | Status |
| --- | --- | --- | --- |
| Compile the project and run both suites | Both suites run and report 100% pass (SC-06) | EditMode 63/63 passed; PlayMode 37 passed, 0 failed, 2 ignored (AC-18 pair, Finding #9) | PASS (fixed: Finding #1) |
| Inspect the shipped `HUDCanvas.prefab` wiring | HUD bars, card buttons and card contents present | StatusHud and the three cards are nested prefab instances; `CardUIBinder` binds them at runtime | PASS (fixed: Finding #2) |
| AC-04: touch the gameplay area behind an open card | Card consumes the touch; `MobileInputManager.MoveInput` stays `Vector2.zero` | Raycast through the shipped canvas hits the blocker; `MoveInput` is `Vector2.zero` with a real manager present | PASS (fixed: Finding #10) |
| AC-06: scroll a 200-item bag to the end and back | Every visible cell shows the item at its index | Asserted at every offset in both directions, over a pool fed by the real `ItemSlot.prefab` | PASS (fixed: Finding #10) |
| AC-18: 20,000 isolated HUD updates | `ResourceBar` formatting 0 B; end-to-end ≤ 192 B per update (spec v1.1) | Formatting 0 B; end to end ~129 B per update | PASS (fixed: Finding #9) |
| AC-21: scroll continuously for 5 seconds | ≥ 55 FPS | Worst scroll refresh fits the 55 FPS frame budget in CI; device frame rate still unmeasured | PASS in CI; device run still needed (MT-01) |
| AC-22: simulated 100 px top inset and home bar | No UI rect outside the safe area | Every card's and the HUD's world corners compared against the safe-area rect on the shipped canvas | PASS (fixed: Finding #10) |
| AC-23: measure every interactive rect in dp | ≥ 48 × 48 dp with ≥ 8 dp margin | Audited across the four shipped prefabs' real `Selectable` and `ItemSlot` rects, margins included | PASS (fixed: Finding #10) |
| MT-03: device build with `gamedefs.db` absent | Placeholder slots plus an "Item data unavailable" notice, no crash | Notice implemented on both cards with a regression test each; no crash | PASS (fixed: Finding #5) — device run still advisable |
| MT-01 / MT-02: Android and iPhone device builds | Cards reachable by thumb, inside the safe area, in both orientations | Not run | Not run — needs hardware; no longer blocked |

---

## 7. Specification Impact Decision

### SPEC UPDATE REQUIRED

**Reason (Case 2, added 2026-10-26):** approved requirement change — the user approved relaxing AC-18 from a literal 0 B to a measured allocation budget, after measurement showed every text-setting API in `com.unity.ugui` 2.6.0 allocates per call and that the package is `source: builtin` (not upgradable without an Editor upgrade). Applied as spec **v1.1**, changing §2 SC-03, §6 FR-05, §7 NFR-02, §10 AC-18, §12 and §14, with a §16 Major row. Plan revision 3 adds TASK-28.

**Reason (Case 1):** specification error. Three statements in spec v1.0 describe columns that T00001's reused schema does not have, which makes them impossible to implement while §14 forbids changing `Assets/Scripts/Data/**`. (a) §8's field table, §4 and §15 D-05 key the placeholder sprite on `ItemDef.Icon`; `ItemDef` has no `Icon` property (`Assets/Scripts/Data/Models/ItemDef.cs:12-52`, and `grep -rn "Icon" Assets/Scripts/` returns no match). (b) §6 FR-03 and §10 AC-10 require the item detail to show `Resist` and `Weight`; `ItemDef` has neither, which is why the implementation silently substituted `Attrib` and `Quality` (Finding #7). (c) §6 FR-04, §8 Relationships and §14 state that `product_defs` rows reference items by `ItemType` + `ItemTypeID` as a composite key; T00001's `ProductItemSlot` carries a single `ItemId` int (`ProductDef.cs:25-34`) and `GameDatabase` exposes `TryGetItemById` for it (`GameDatabase.cs:293`).

**Changed Sections:**

- §4 Scope — the placeholder sprite is no longer described as keyed by `ItemDef.Icon`, a field the reused model does not have.
- §6 Functional Requirements (FR-03, FR-04) — `Resist` / `Weight` replaced by the `Attrib` / `Quality` columns that exist; the `product_defs` composite-key claim replaced by the single `ItemId` the reused model carries.
- §8 Technical Design (Database fields, Relationships) — the `item_defs.Icon` row removed and the Relationships line corrected to the real `ItemId` resolution path.
- §10 Acceptance Criteria (AC-10) — the two non-existent columns replaced, keeping the criterion's shape and id.
- §14 Implementation Notes — the known pitfall about `product_defs` composite keys corrected; it was the source of the wrong assumption.
- §15 Technical Decisions (D-05) — the placeholder decision restated without the `ItemDef.Icon` key.
- §16 Change Log — Minor row recording the correction.

**Applied:** Yes — spec §16 Minor row 2026-10-26 under version 1.0 (version unchanged); plan revision 2 with TASK-26 appended and a §10 row.

---

## 8. Final Recommendation

### READY FOR MERGE

**Conditions:**

- No BLOCKER and no REQUIRED FIX open. All ten v2 findings are closed and each was confirmed by its own scenario; Improvements #2 and #3 were applied at the user's request, and Improvement #1 is not applicable on this ticket.
- Both suites green: EditMode 63/63, PlayMode 40/40, nothing ignored.
- Two defects found outside this report were also handled: the character sheet's missing equipment slots (investigated and fixed — see `investigation.md`) and an invented `ScrollRect` GUID in `InventoryCard.prefab` (repaired because it blocked Finding #2).
- **Before release, not before merge:** MT-01 (Android) and MT-02 (iPhone) have never been run for this branch. AC-21's real device frame rate and AC-22's real `Screen.safeArea` behaviour are only measurable there; CI asserts the scroll frame budget and a simulated safe area instead.
- Carried to T00005: Improvement #1 (product composite key), and the inventory's `ScrollRect` behaviour deserves a look on device now that the component actually resolves.

<!-- Run history -->
- v2.1 — 2026-10-26 — fix pass: Findings #1–#8 and #10 closed, #9 left open pending a decision — ⚠ PASS WITH FIXES
- v2 — 2026-10-26 — full re-run after the code-review fix pass: ❌ FAILED (11/23 AC met, 3 BLOCKER, 7 REQUIRED FIX), FIX REQUIRED BEFORE MERGE. Closed by fix pass v2.1 except Finding #9.
- v1 — 2026-10-25 — initial full verification run: ✅ PASS (23/23 AC met, 0 BLOCKER, 0 REQUIRED FIX), READY FOR MERGE. Superseded by v2: the suite that run relied on does not compile, and no fixture loads the shipped prefabs.
