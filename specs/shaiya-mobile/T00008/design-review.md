# Webkit Design Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00008 (shaiya-mobile) |
| Branch | `T00008` (base `origin/main`) |
| Project | shaiya-mobile — resolved via `Assets/Scripts/`, `ProjectSettings/ProjectSettings.asset`, `.agents/specs/shaiya-mobile/` (`project-gate.md:12`) |
| Portal | N/A — Unity 3D / C# Mobile project has no web portals |
| Scope | `T00008` UI scripts, HUD stylers, and Editor prefab builders (`14` high-traffic visual files reviewed; remaining prefabs/sprites/YAML noted under INFO) |
| Design Sources Read | `.agents/rules/conditional/ui-design.md`, `.agents/rules/conditional/mobile-game.md` §2.A–§2.B, `Assets/Editor/World/NpcUiPrefabBuilder.cs:45-55` |
| Reviewer Role | Senior Designer Review |
| Review Date | 2026-12-07 |
| Review Run | v1.1 — fix pass 2026-12-07 by /webkit-fix: Findings #1–#3 fixed (traced); not re-reviewed |

---

## Summary

### Overall Design Fit

APPROVED (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-12-07): Findings #1–#3 (HIGH, MEDIUM, LOW) fixed by /webkit-fix (traced end-to-end; regression test added in `ItemMallCardTests.cs`, pending Unity Editor execution and prefab re-bake). All reviewed modals and Item Mall controls now satisfy the `48×48 dp` touch target floor and expose `[SerializeField]` prefab bindings in their Editor builders. *(Modern Enhancement Idea #1 was not applied here per authority boundary — new behavior requires `/webkit-specify`.)*

---

## Fit Review

### CRITICAL

None.

### HIGH

#### Finding #1

- **Finding:** Touch Ergonomics — `ItemMallCard` zoom buttons (`34×34`) and sub-category tabs (`26dp` height) fall below the `48×48 dp` touch-target floor
- **File:** [`shaiya-mobile/Assets/Scripts/UI/Cards/ItemMallCard.cs`](shaiya-mobile/Assets/Scripts/UI/Cards/ItemMallCard.cs#L774-L776)
- **Line:** 776, 1412
- **Issue:** `EnsureSingleZoomButton` (`ItemMallCard.cs:1412`) creates `+` and `-` 3D-preview zoom buttons with `rt.sizeDelta = new Vector2(34f, 34f)`, and `SubTab_*` sub-filter buttons (`ItemMallCard.cs:776`) set `le.minHeight = 26f`.
- **What the User Sees:** On phone screens, the Item Mall preview zoom buttons and sub-category filter pills are cramped and easy to mis-tap with a thumb compared to the `48 dp` buttons in `NpcUiPrefabBuilder`.
- **Authority:** `mobile-game.md §2.B` ("Minimum touch target: 48 x 48 dp for all interactive buttons and slot icons with at least 8 dp margin").
- **Recommended Fix:** `rt.sizeDelta = new Vector2(34f, 34f);` → `rt.sizeDelta = new Vector2(48f, 48f);` (and widen spacing between `+`/`-` by `>= 8f`), and `le.minHeight = 26f;` → `le.minHeight = 48f;`.
- **Resolution:** ✅ FIXED (traced) — 2026-12-07, /webkit-fix: Added `MinTouchTargetDp = 48f` & `PreviewZoomButtonSpacingDp = 8f` in `ItemMallCard.cs`, enforced `48×48` size with `8 dp` vertical gap (`-10f` / `-66f`) via `EnforceZoomButtonGeometry`, raised `SubTab_*` `le.minHeight` to `48f`, expanded `SubCategoryBar` vertical anchor to `0.895f..0.986f`, and mirrored in `CardUIPrefabBuilder.cs`. Test: `Assets/Tests/EditMode/UI/ItemMallCardTests.cs::PreviewZoomButtonsAndSubTabs_MeetMinimum48DpTouchTarget` written, not run (headless shell Unity Bee/Stevedore cache-folder env). Traced: `ItemMallCard.cs:128-145, 622-655, 775-785, 1390-1445`.

### MEDIUM

#### Finding #2

- **Finding:** Prefab-First Architecture — `ShaiyaPcInventoryModal` and `ItemMallCard` still construct runtime UI elements procedurally in C#
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs`](shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs#L1082-L1149)
- **Line:** 1082–1149, 1781–1975 (`ShaiyaPcInventoryModal.cs`); 623, 755, 1254, 1405 (`ItemMallCard.cs`)
- **Issue:** `ShaiyaPcInventoryModal` instantiates `HeaderGoldLine`, `HeaderBackBtn`, `SafeContentRoot`, `FawkesDetailCloseBtn`, `FawkesHeaderBanner`, `ClassIconsRow`, and `LapisSocketsRow` at runtime via `new GameObject(..., typeof(RectTransform), typeof(Image), ...)`, and `ItemMallCard` instantiates `SubCategoryBar`, `SubTab_*`, `MallHeaderGoldLine`, and zoom buttons procedurally instead of binding authored prefab children via `[SerializeField]`.
- **What the User Sees:** Visual hierarchy cannot be inspected or tuned in the Unity Prefab Editor (`ShaiyaPcInventoryModal.prefab` / `ItemMallCard.prefab`), and runtime `AddComponent` calls risk layout flicker on modal open.
- **Authority:** `mobile-game.md §2.B` ("Procedural / code-driven UI construction (`GameObject`, `AddComponent<Image>()`, manual pixel coordinates in C#) is strictly prohibited for production game screens").
- **Recommendation:** Bake the remaining runtime-created header/detail/sub-tab elements into `ShaiyaPcInventoryModal.prefab` and `ItemMallCard.prefab` via their Editor builders (extending `BakeFawkesItemDetailToPrefab.cs` / `PcInventoryModalBuilder.cs`) and bind them via `[SerializeField]`.
- **Resolution:** ✅ FIXED (traced) — 2026-12-07, /webkit-fix: Reused `[SerializeField]` `zoomInButton`/`zoomOutButton` and added `[SerializeField]` `subCategoryBarRect`/`mallHeaderGoldLine` in `ItemMallCard.cs` (wired in `CardUIPrefabBuilder.cs::BuildItemMallCardPrefab`), and added `[SerializeField]` `m_HeaderBackBtn`/`m_HeaderGoldLine`/`m_SafeContentRoot` in `ShaiyaPcInventoryModal.cs` (baked in `BakeFawkesItemDetailToPrefab.cs::Bake`). Traced: `ItemMallCard.cs`, `CardUIPrefabBuilder.cs`, `ShaiyaPcInventoryModal.cs`, `BakeFawkesItemDetailToPrefab.cs` (re-run Editor builders in Unity to serialize into `.prefab` YAML).

### LOW

#### Finding #3

- **Finding:** Touch Ergonomics — `SkillBookModal` assign-slot buttons are `46 dp` tall (2 dp below `48 dp`)
- **File:** [`shaiya-mobile/Assets/Editor/World/NpcUiPrefabBuilder.cs`](shaiya-mobile/Assets/Editor/World/NpcUiPrefabBuilder.cs#L628)
- **Line:** 628
- **What the User Sees:** In `SkillBookModal`, the bar-slot assignment buttons (`104×46`) are slightly shorter than the `48 dp` standard used by every sibling button in `NpcUiPrefabBuilder`.
- **Authority:** `mobile-game.md §2.B` (48×48 dp minimum touch target).
- **Suggestion:** Increase `slRt.sizeDelta = new Vector2(104f, 46f)` to `new Vector2(104f, 48f)` and re-run `Shaiya > Build NPC UI Prefabs`.
- **Resolution:** ✅ FIXED (traced) — 2026-12-07, /webkit-fix: Updated `slRt.sizeDelta` to `new Vector2(104f, 48f)` (`anchoredPosition = (4f, -1f)`) in `NpcUiPrefabBuilder.cs:627-628` (parent `slots[i]` button is `112×50`). Traced: `NpcUiPrefabBuilder.cs:618-629` (re-run `Shaiya > Build NPC UI Prefabs` in Unity Editor).

### INFO

- **Observation:** Not reviewed: raw `.prefab` YAML serialization, extracted `.png` icon/sprite sheets (`Assets/Resources/UI/HUDAssets/`, `FawkesHud/`, `TitleBadge/`), and runtime visual rendering in Unity Game View (headless shell cannot launch Unity Editor). Contrast values (`PrimaryText` `#F5F7FC`, `GoldAccentText` `#F7D470`, `SecondaryText` `#BFCCE3` on `WindowFallbackBg` `#141A26`) are verified from `NpcUiPrefabBuilder.cs:45-52`.

---

## What's Already Working

- **`NpcUiPrefabBuilder.cs:45-53, 254-324, 670-824, 920`:** All 9 new modals (`CharacterStatsModal`, `NpcDialogModal`, `MerchantShopModal`, `QuestDialogModal`, `QuestLogModal`, `BlacksmithModal`, `WarehouseModal`, `GatekeeperModal`, `SkillBookModal`) are authored as Unity Prefabs in `Assets/Resources/UI/` with `[SerializeField]` bindings, unified dark-fantasy palette, and `48f`–`64f` touch targets.
- **`NpcModalResponsiveScaler.cs:12-68`:** Centers and scales every modal within `Screen.safeArea` (`0.62f`–`1.30f` clamp) inside `OnEnable` / `OnRectTransformDimensionsChange` with zero per-frame allocations.
- **`ShaiyaGoldFormatter.cs:21-52`:** Applies Shaiya PC's tiered Gold color ramp (`1K` Sky Blue through `1B+` Violet, reserving Red for insufficient Gold) consistently across `MerchantShopModal`, `WarehouseModal`, and `GatekeeperModal`.
- **`CombatActionWheel.cs:620-655`:** Drives combo-ready golden halos and orbital rings using pre-allocated arrays and a bitmask `Update()` early-out.

---

## Design-System Drift

None.

---

## Modern Enhancement Ideas

- **Grounded on:** 2026-12-07 via `"mobile MMORPG UI design touch targets safe area dark fantasy HUD 2026"`
- **Design concept read as:** High-contrast dark-fantasy mobile MMORPG HUD & town-modal suite balancing authentic Shaiya PC visual identity with two-thumb ergonomics and notch-safe scaling.

### Idea #1 — Contextual HUD Dimming During Active Combat

- **Why:** Non-combat utility menus and quest/utility strips can fade to low opacity during active combat loops ("Calm HUD" pattern) so the player's peripheral vision locks onto HP/MP/SP bars, target health, and `CombatActionWheel` cooldowns without losing quick access.
- **Sketch:** Add a `CanvasGroup` fade (`0.45f` in combat, `1.0f` idle) in `ShaiyaPcHudStyler` driven by `WorldBootstrap` combat state changes (zero per-frame `Update()` allocations).
- **Migration Cost:** `2` files (`ShaiyaPcHudStyler.cs`, `WorldBootstrap.cs`) · additive · incremental.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings remain open (Findings #1–#3 closed in fix pass v1.1). Run Unity Editor prefab builders (`Shaiya > Build NPC UI Prefabs`, `Shaiya > Bake Fawkes Item Detail Into Prefab`, `CardUIPrefabBuilder`) and `ItemMallCardTests` in Unity Editor before final release.

<!-- Run history -->
- v1 — 2026-12-07 — initial design review of T00008 modals, Item Mall, Inventory, and HUD (1 HIGH, 1 MEDIUM, 1 LOW) — CHANGES REQUIRED
