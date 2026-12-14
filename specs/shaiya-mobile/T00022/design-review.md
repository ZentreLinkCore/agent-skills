# Webkit Design Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00022 (shaiya-mobile) |
| Branch | `T00022` (base `main`) |
| Project | `shaiya-mobile` — resolved via Unity `Assets/` + `ProjectSettings/` |
| Portal | N/A — Unity mobile game client (no web portals) |
| Scope | `T00022` visual UI files (`WorldMapModal.cs`, `WorldMapPrefabBuilder.cs`, `GatekeeperModal.cs`, `StatusHud.cs`, `ShaiyaPcHudStyler.cs`) — 5 files |
| Design Sources Read | `.agents/rules/conditional/mobile-game.md` §2–§3, `.agents/skills/engineering/references/ui.md`, `Assets/Editor/World/WorldMapPrefabBuilder.cs`, `Assets/Scripts/Combat/WorldMapModal.cs` |
| Reviewer Role | Senior Designer Review |
| Review Date | 2026-12-14 |
| Review Run | v1.1 — fix pass 2026-12-14 by `/webkit-fix`: Findings #1–#2 fixed; not re-reviewed |

---

## Summary

### Overall Design Fit

APPROVED (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-12-14): Findings #1–#2 fixed by `/webkit-fix` and verified with `WorldMapDataTests` (38/38 passed, including `WorldMapModalPrefab_MeetsMinimum48DpTouchTargets`). `WorldMapModal`, `ZoneMap`, `GatekeeperModal`, and `StatusHud`'s `MapButton` fit the Shaiya Mobile obsidian & brushed-gold dark-fantasy design system cleanly with `>= 48dp` touch targets and centralized `NpcModernPalette` tokens.

---

## Fit Review

### CRITICAL

None.

### HIGH

None.

### MEDIUM

#### Finding #1

- **Finding:** Touch Ergonomics — `CloseButton` and category tab pills in `WorldMapModal.prefab` are `44dp` instead of `>= 48dp`
- **File:** [`shaiya-mobile/Assets/Editor/World/WorldMapPrefabBuilder.cs`](shaiya-mobile/Assets/Editor/World/WorldMapPrefabBuilder.cs#L124) (and [line 141](shaiya-mobile/Assets/Editor/World/WorldMapPrefabBuilder.cs#L141))
- **Line:** 124
- **Issue:** `CloseButton` is authored at `44f x 44f` (line 124) and the 4 category tab pills (`All`, `Normal`, `PvP`, `Boss`) are authored at height `44f` (line 141, despite the comment on line 130 stating `// Category tab pills row (48dp height)`), falling below the `48dp` touch-target floor while `ZoneMap`'s Close button (line 39) uses `56x56`.
- **What the User Sees:** On compact mobile screens where `NpcModalResponsiveScaler` scales the `920x580` card down, tapping the top-right `X` close button or switching between `All`/`Normal`/`PvP`/`Boss` tabs is noticeably tighter than tapping the `56dp` map rows or `52dp` Teleport button.
- **Authority:** `mobile-game.md §3` (Touch Ergonomics: `>= 48dp`) · `spec.md §10 AC-04`
- **Recommendation:** `MakeIconButton(winRect, "CloseButton", winW - 56f, 12f, 44f, 44f, ...)` → `MakeIconButton(winRect, "CloseButton", winW - 60f, 10f, 48f, 48f, ...)` and tab height `44f` → `48f` (shifting `MapScroll` / `DetailsPanel` `y` from `128f` → `130f` and rebuilding `WorldMapModal.prefab`).
- **Resolution:** ✅ FIXED — 2026-12-14, `/webkit-fix`: raised `CloseButton` to `48x48dp` and category tabs to `48dp` height in `WorldMapPrefabBuilder.cs:124,141`, shifted list/detail panels to `y=130f` (`h=390f`), and rebuilt `Assets/Resources/UI/WorldMapModal.prefab`. Test: `WorldMapDataTests.WorldMapModalPrefab_MeetsMinimum48DpTouchTargets` (38/38 passed).

### LOW

#### Finding #2

- **Finding:** Token Consistency — obsidian & brushed-gold palette constants duplicated across `WorldMapModal.cs` and `WorldMapPrefabBuilder.cs`
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/WorldMapModal.cs`](shaiya-mobile/Assets/Scripts/Combat/WorldMapModal.cs#L30) (and [`WorldMapPrefabBuilder.cs`](shaiya-mobile/Assets/Editor/World/WorldMapPrefabBuilder.cs#L23))
- **Line:** 30
- **What the User Sees:** Risk of subtle color drift between prefab initial state and runtime active/selected tinting if one file's gold or slate tint is adjusted without the other.
- **Authority:** `mobile-game.md §2` / sibling dark-fantasy modal palette (`NpcModern`)
- **Suggestion:** Centralize `GoldAccent`, `PrimaryText`, `SecondaryText`, `GoldInk`, `DangerText`, and `DividerColor` into a shared static `NpcModernPalette` struct or `ScriptableObject` theme asset referenced by both runtime modals and Editor prefab builders.
- **Resolution:** ✅ FIXED — 2026-12-14, `/webkit-fix`: created shared `NpcModernPalette` (`shaiya-mobile/Assets/Scripts/Combat/NpcModernPalette.cs`) and wired `WorldMapModal.cs` and `WorldMapPrefabBuilder.cs` to it. Test: `WorldMapDataTests` (38/38 passed).

### INFO

- **Observation:** Not reviewed: 3D world shaders (`ShaiyaModernOceanWater.shader`, `ShaiyaModernTreeWind.shader`, `ShaiyaSafeZoneVeil.shader`), particle VFX textures, and runtime device screenshots (no live device viewport attached; contrast ratios computed mathematically from RGBA literals in `WorldMapModal.cs` and `WorldMapPrefabBuilder.cs`).

---

## What's Already Working

- `WorldMapPrefabBuilder.cs:74-81` & `107`: Reuses the shared `Assets/Art/UI/NpcModern/` 9-slice sprites (`mod_window_card`, `mod_panel_recessed`, `mod_panel_raised`, `mod_panel_selected`, `mod_btn_gold`, `mod_tab_active`, `mod_tab_normal`, `mod_close_circle`) and `NpcModalResponsiveScaler` from `GatekeeperModal` and `QuestLogModal`.
- `WorldMapPrefabBuilder.cs:185-190` & `220-222`: Map list rows (`56dp`) and the primary `TeleportButton` (`312x52dp`) exceed the `48dp` mobile touch-target floor with clear visual hierarchy.
- `WorldMapModal.cs:30-34`: High-contrast dark-fantasy palette (`GoldAccent` `#F7D470`, `PrimaryText` `#F5F7FC`, `SecondaryText` `#BFCDE3` on `#141926` obsidian; `GoldInk` `#291A05` on `#D9A640` gold button) exceeds WCAG AA across all text roles.
- `ShaiyaPcHudStyler.cs:1395-1460`: `MapButton` matches the top-right HUD cluster (`Settings`, `Quests`, `Skills`) in both landscape and portrait poses, verified by `StatusHudTopLayoutTests` (5/5 passed).

---

## Design-System Drift

None.

---

## Modern Enhancement Ideas

- **Grounded on:** No web search performed — grounded in Unity UGUI/TMP mobile RPG ergonomics and the existing `NpcModern` dark-fantasy system (lower external-trend confidence).
- **Design concept read as:** A high-density dark-fantasy world teleportation directory where fast thumb scanning, faction clarity, and safe confirmation during the 5s departure cast matter most.

### Idea #1 — Shared `NpcModernTheme` ScriptableObject for Runtime Modals & Prefab Builders

- **Why:** Eliminates duplicated `Color` literals across `WorldMapModal`, `GatekeeperModal`, `QuestLogModal`, and Editor prefab builders while enabling one-click dark-fantasy palette tuning across all modals.
- **Sketch:** `[CreateAssetMenu(menuName = "Shaiya/UI/NpcModernTheme")] public sealed class NpcModernTheme : ScriptableObject { public Color GoldAccent; public Color PrimaryText; public Color SecondaryText; public Color GoldButtonInk; public Color DangerText; }`
- **Migration Cost:** 4–6 modal/builder files · additive · incremental per modal.

### Idea #2 — Subtle Category Badge Tint & Cast-Interrupt Visual Hint

- **Why:** Adding a compact pill tint (`PvP` crimson, `Boss` amber, `Normal` emerald) on each map row and a subtle `"Move to cancel"` subtitle on the 5s departure cast bar improves scan speed and teaches the cancellable-cast mechanic without cluttering the modal.
- **Sketch:** `rowTmp.text` rich-text pill prefix + `ShaiyaPcHudStyler.ShowCastBar("Teleporting to " + name + " (Move to cancel)", ...)`
- **Migration Cost:** 2 files (`WorldMapModal.cs`, `WorldBootstrap.cs`) · additive · incremental.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings.

<!-- Run history -->
- v1 — 2026-12-14 — 0 CRITICAL, 0 HIGH, 1 MEDIUM, 1 LOW — APPROVED WITH COMMENTS
