# Webkit Design Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | R00001 (shaiya-mobile) |
| Branch | R00001 at `3e09a89` (base `origin/main`) |
| Project | shaiya-mobile — resolved via `Assets/`, `ProjectSettings/` and `.agents/specs/shaiya-mobile/` (project-gate.md); Unity 6 UGUI + TextMeshPro, no web styling system |
| Portal | N/A — project has no portals |
| Scope | R00001's visual layer — 9 files: builders `Assets/Editor/ScaffoldBuilder.cs`, `HudStyleBuilder.cs`, `CardUIPrefabBuilder.cs` (where every colour, size, sprite and font is set); runtime visuals `CombatActionWheel.cs` (Auto highlight), `QuickPotionBar.cs` (count dimming); generated prefabs `CombatActionWheel`, `Hud/StatusHud`, `Hud/SideUtilityBar`, `Hud/QuickPotionBar` |
| Design Sources Read | `.agents/rules/conditional/ui-design.md` §1 (§2–§4 are Vue-only); `mobile-game.md` §2.A, §2.B, §2.D, §3; `Assets/Scripts/UI/CardPalette.cs:21-101` (token layer and the 4.5:1 label rule); `Assets/Scripts/UI/CanvasMetrics.cs:36-44` (worst-case support device); `Assets/Editor/HudStyleBuilder.cs:24-58` (HUD style constants); `Assets/Tests/EditMode/UI/CardPaletteContrastTests.cs`; T00002 and T00003 `design-review.md` (the project's precedents: Knob sprites and outlines, the 12 dp type floor, measured contrast) |
| Reviewer Role | Senior Designer Review |
| Review Date | 2026-10-31 |
| Review Run | v1.1 — fix pass 2026-10-31 by /webkit-fix: Findings #1–#7 fixed; not re-reviewed |

---

## Summary

### Overall Design Fit

APPROVED (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-10-31): Findings #1–#7 fixed by /webkit-fix and confirmed by their own tests (EditMode 109/109, PlayMode 57/57); the Modern Enhancement Ideas were not applied (they are not fixes). The review as written follows.

The thumb cluster reads as part of this product. It uses T00002's round Knob sprites, outlines and slot fill, `TouchScaleFeedback`, and the measured touch sizes. The new top HUD is the problem: its positions are fixed for a canvas at least ~2032 units wide.
- **Portrait (worst case):** the Bag / Char / Mall buttons sit on top of the HP and MP bars, and the target frame runs off the right edge.
- **16:9 landscape, the support matrix's worst-case device:** the Mall button covers the end of the target's HP bar.

Text contrast and size also regress below the floors T00003 established.

---

## Fit Review

### CRITICAL

#### Finding #1

- **Finding:** Layout — in portrait the top-right menu covers the player's HP / MP / SP bars and the target frame leaves the screen
- **File:** [`shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs`](../../../../shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs#L121)
- **Line:** 121–128 (TargetFrame at a fixed `Dp(284)` from the left, `Dp(220)` wide); 241–256 (menu at a fixed `-Dp(106)` from the right, 2 × 3 on a 58 dp step); output `Hud/StatusHud.prefab` (StatusHud stretches the full width)
- **Issue:** Every top-HUD element is pinned to a corner at a fixed offset, so their horizontal extents only stay apart on a wide canvas. In portrait on the support matrix's worst-case device (1080 × 1920 @ 420 dpi, canvas 1080 units wide at scale 1.0, `CanvasMetrics.cs:36`):
  - The menu spans x 371–802. The PlayerFrame bars span x 199–672 (HP at y 42–89, MP at y 100–142, SP at y 152–194).
  - `ItemMallButton` and `CharacterButton` (row 0, y 31–157) sit on the HP and MP bars, and `SettingsButton` and `QuestButton` (row 1, y 184–310) on the SP bar.
  - `TargetFrame` spans x 745–1323, so 243 units hang off the right edge, and it overlaps `InventoryButton` (676–802) and `MinimapFrame` (823–1048).
- **What the User Sees:** In portrait, the player's HP, MP and SP readouts are hidden under six grey menu buttons. The target's name and HP bar are cut off at the screen edge and drawn under the minimap. The HUD's most important number (own HP) is unreadable.
- **Authority:** `mobile-game.md` §2.B (safe-area, no clipping); spec 1.1 EC-06 and AC-20 make portrait a supported orientation; `CanvasMetrics.cs:36` names 1080 × 1920 as a supported device.
- **Recommended Fix:** Give `StatusHud` portrait positions and apply them while its rect is taller than wide, using the same pattern as `QuickPotionBar.ApplyLayout` (`QuickPotionBar.cs:115`).
  - **Portrait target frame:** anchor/pivot `(0,1)`, position `(Dp(12), -Dp(131))`, i.e. under the PlayerFrame.
  - **Portrait menu:** right-anchored under the minimap. Row 0 at y `-Dp(131)`, row 1 at `-Dp(189)`; columns at x `-Dp(12)`, `-Dp(70)`, `-Dp(128)`.
  - Checked at 1080 wide: target 31–478 against menu 618–1048 is a 140-unit gap; the menu (y 344–622 from the top) stays clear of the minimap above and the wheel block below.
  - Add a layout test that builds `StatusHud.prefab` at 1920 × 1080 and 1080 × 1920 canvases and asserts that PlayerFrame, TargetFrame, MinimapFrame and the 6 menu buttons are pairwise ≥ 8 dp apart and inside the canvas.
- **Resolution:** ✅ FIXED — 2026-10-31, /webkit-fix: `StatusHud` gains `HudPose` orientation poses applied when its container is taller than wide (`StatusHud.cs:56, 242`); in portrait the builder places the target frame under the player frame and the menu under the minimap, 134 dp down (`CardUIPrefabBuilder.cs:299-326`). Test: `Assets/Tests/EditMode/UI/HudDesignTests.cs:132` `TopHud_Portrait_KeepsEveryElementApartAndOnScreen` (failed before: "TargetFrame runs off the right edge (1323 > 1080)"; passes now) and `:147` `StatusHud_ApplyLayout_…`.

### HIGH

#### Finding #2

- **Finding:** Layout — on a 16:9 landscape screen the Mall button covers the target's HP bar
- **File:** [`shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs`](../../../../shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs#L127)
- **Line:** 127–128 (TargetFrame position and size); 241 (`menuRight`)
- **Issue:** Same construct as #1, landscape case. At 1920 × 1080 the canvas is 1920 wide: `TargetFrame` spans x 745–1323 and `ItemMallButton` 1211–1337 (row 0, y 31–157). They overlap by 112 units (≈ 43 dp). The layout only clears on screens wider than ~2:1 (canvas ≥ 2032 units). It works on the 2340 × 1080 reference phone, but not on 16:9 phones or any tablet.
- **What the User Sees:** On a 16:9 phone in landscape, the Mall button sits on the right end of the target frame, hiding the end of the target's HP bar. In combat the bar looks fuller than the target really is.
- **Authority:** `CanvasMetrics.cs:36` (1080 × 1920 is in the support matrix); spec §8 A-03 reference canvas 1920 × 1080.
- **Recommended Fix:** Same edit as #1. In landscape, narrow the target frame and centre it.
  - `targetFrameRect.anchorMin = anchorMax = pivot = new Vector2(0.5f, 1f); anchoredPosition = new Vector2(0f, -CanvasMetrics.Dp(12f)); sizeDelta = new Vector2(CanvasMetrics.Dp(170f), CanvasMetrics.Dp(56f));`
  - Target HP bar `CanvasMetrics.Dp(150f)` → `CanvasMetrics.Dp(110f)`.
  - At 1920 wide it spans 737–1183: 8.7 dp clear of the PlayerFrame and 10.7 dp clear of the Mall button.
- **Resolution:** ✅ FIXED — 2026-10-31, /webkit-fix: the target frame is 170 dp wide and anchored top-centre in landscape (`CardUIPrefabBuilder.cs:121-135`), with its HP bar at 110 dp and name at 118 dp. Test: `Assets/Tests/EditMode/UI/HudDesignTests.cs:140` `TopHud_Landscape16x9_KeepsTheMenuOffTheTargetFrame` (failed before: "TargetFrame and ItemMallButton are -42.6 dp apart"; passes now).

#### Finding #3

- **Finding:** Contrast — the `AUTO` label disappears when Auto is on, and the compass "N" falls short
- **File:** [`shaiya-mobile/Assets/Scripts/Input/CombatActionWheel.cs`](../../../../shaiya-mobile/Assets/Scripts/Input/CombatActionWheel.cs#L76)
- **Line:** `CombatActionWheel.cs:76` (`m_AutoActiveColor` amber) and `:749` (only the fill changes); `ScaffoldBuilder.cs:214` (the label is discarded with `out _`); `CardUIPrefabBuilder.cs:205` (compass colour)
- **Issue:**
  - The Auto button's white caption stays white when the fill turns amber `(0.95, 0.72, 0.15)`: **1.80:1**. Idle it is 8.08:1.
  - The red compass "N" `(0.95, 0.35, 0.35)` on the map background `(0.12, 0.18, 0.28)` is **4.14:1**.
  - Both are text, so both need 4.5:1.
- **What the User Sees:** The moment the player turns Auto on, the button becomes a blank yellow disc: the label they just tapped vanishes, in every scene. The "N" on the minimap is faint.
- **Authority:** WCAG 2.1 SC 1.4.3 (4.5:1); `CardPalette.MinLabelContrast = 4.5f` (`CardPalette.cs:21`); T00003 Finding #3 (SP label, 3.03:1, graded HIGH).
- **Recommended Fix:**
  - **Auto label:** `CreateWheelButton(rootGo.transform, "AutoButton", "AUTO", out _)` → `out TMP_Text autoLabel`, serialized into a new `m_AutoLabel`.
  - Add `[SerializeField] private Color m_AutoActiveLabelColor = new Color(0.09f, 0.10f, 0.14f, 1f);`, the `CardPalette.SurfaceCard` value: **9.66:1** on the amber.
  - In `RefreshAutoHighlight`, also set `m_AutoLabel.color = on ? m_AutoActiveLabelColor : Color.white;`.
  - **Compass:** `new Color(0.95f, 0.35f, 0.35f, 1f)` → `new Color(1f, 0.5f, 0.5f, 1f)`, **5.61:1**.
- **Resolution:** ✅ FIXED — 2026-10-31, /webkit-fix: the wheel serializes `m_AutoLabel` (wired by `ScaffoldBuilder`) and recolours it with the highlight, near-black on the active amber, 9.66:1 (`CombatActionWheel.cs:63, 774`); compass "N" uses `CardPalette.CompassNorth` (1, 0.5, 0.5), 5.61:1. Tests: `Assets/Tests/EditMode/UI/HudDesignTests.cs:171` `AutoLabel_StaysReadableWhenAutoIsOn` (failed before: caption not wired) and `:199` `CompassNorth_…` (failed before: 4.14:1); both pass now.

#### Finding #4

- **Finding:** Contrast — target and minimap text sits directly on the 3D scene with no backing surface
- **File:** [`shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs`](../../../../shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs#L121)
- **Line:** 121 (`TargetFrame` is a bare `RectTransform`, no `Image`); 145–165 (name and level text, white); 173 (`MinimapFrame` bare); 210–235 (location label white, coords grey `(0.8,0.8,0.8,0.9)`, in the strip below the 72 dp map circle)
- **Issue:** `CardPalette`'s rule is that every white label sits on a measured surface (`LabelBearingSurfaces`, `CardPalette.cs:69-79`, enforced by `CardPaletteContrastTests`). These four labels have no surface at all; their background is whatever the camera sees. White on bright sky is **1.27:1**, white on grass **3.99:1**, and the grey coords on sky **1.23:1**.
- **What the User Sees:** Over a daylight field or a snow map, "Bulbous Eye Fox", "Lv. 70", "Keo / Illin Lake" and the coordinates wash out into the background. They only read over dark terrain.
- **Authority:** WCAG 2.1 SC 1.4.3; `CardPalette.cs:63-79` (labels must sit on a listed surface); T00002 INFO (backdrop variance is this project's equivalent of dark mode).
- **Recommended Fix:**
  - Add a backing plate to the target frame: `new GameObject("TargetFrame", typeof(RectTransform))` → `new GameObject("TargetFrame", typeof(RectTransform), typeof(Image))` with `color = CardPalette.SurfaceCard` and `raycastTarget = false`. White on it is 17.4:1.
  - Add a `LabelPlate` child behind the location and coords strip in `MinimapFrame` (anchors `(0,0)`–`(1,0)`, height covering both labels), same colour.
- **Resolution:** ✅ FIXED — 2026-10-31, /webkit-fix: `TargetFrame` carries a `CardPalette.SurfaceCard` plate (`CardUIPrefabBuilder.cs:133`), and a `LabelPlate` of the same colour sits behind the minimap's location and coords labels (`:215`). Test: `Assets/Tests/EditMode/UI/HudDesignTests.cs:212` `TargetFrameAndMinimapLabels_SitOnAMeasuredSurface` (failed before: "TargetFrame has no backing plate"; passes now).

#### Finding #5

- **Finding:** Legibility — new HUD text renders at 7.4–11.4 dp, below the 12 dp floor T00003 set
- **File:** [`shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs`](../../../../shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs#L37)
- **Line:** `CardUIPrefabBuilder.cs:37` (`FontCaption = Dp(10)`), 151 (target name), 165 (×0.9), 218 (×0.85), 233 (×0.75), 353 (menu captions use `FontCaption`); `HudStyleBuilder.cs:296` (level `Dp(11)`); `ScaffoldBuilder.cs:278` (Auto / page 30 u), 434 (utility captions 26 u), 382 (potion count 28 u)
- **Issue:** On the worst-case device (2.625 units per dp, `CanvasMetrics.cs:41`):
  - coords **7.4 dp**, location and compass **8.4 dp**, target level **8.9 dp**;
  - target name, menu captions and utility captions **9.9 dp**;
  - potion count **10.7 dp**, player level **11.0 dp**, AUTO / `1/3` **11.4 dp**.

  T00003's Finding #2 raised every shipped label to ≥ 12 dp (`FontBody = Dp(12)`, `CardUIPrefabBuilder.cs:34`).
- **What the User Sees:** The minimap coordinates and location are tiny, and the Mount / Sprint / Rest / Target captions and the menu labels need a squint on a phone at arm's length.
- **Authority:** T00003 design-review Finding #2 (6–9 dp text, HIGH; resolved by the dp type ramp); `CardUIPrefabBuilder.cs:34-36` type ramp.
- **Recommended Fix:**
  - `FontCaption = Mathf.RoundToInt(CanvasMetrics.Dp(10f))` → `Mathf.RoundToInt(CanvasMetrics.Dp(12f))`, and drop the `* 0.9f`, `* 0.85f` and `* 0.75f` multipliers at 165, 218 and 233. Raise the minimap frame from `Dp(100)` to `Dp(112)` tall so the two labels fit.
  - `HudStyleBuilder.cs:296` `Dp(11f)` → `Dp(12f)`.
  - `ScaffoldBuilder.cs:278 / 382 / 434` `30f` / `28f` / `26f` → `Mathf.RoundToInt(ShaiyaMobile.UI.CanvasMetrics.Dp(12f))` (32 u). Check that "Sprint" fits its 112-unit circle; if it doesn't, shorten the caption rather than shrink the font.
- **Resolution:** ✅ FIXED — 2026-10-31, /webkit-fix: `FontCaption` → `Dp(12)` with the ×0.9 / ×0.85 / ×0.75 multipliers removed and the minimap raised to 112 dp (`CardUIPrefabBuilder.cs:38`); level label `Dp(12)` (`HudStyleBuilder.cs`); wheel, utility and potion captions use `CaptionFontSize` = `Dp(12)` (`ScaffoldBuilder.cs`). Test: `Assets/Tests/EditMode/UI/HudDesignTests.cs:240` `EveryR00001HudLabel_MeetsThe12DpFloor` (failed before: "Level is 11.0 dp"; passes now).

### MEDIUM

#### Finding #6

- **Finding:** Contrast — an empty potion slot's "0" is dimmed to 2.73:1
- **File:** [`shaiya-mobile/Assets/Scripts/UI/Hud/QuickPotionBar.cs`](../../../../shaiya-mobile/Assets/Scripts/UI/Hud/QuickPotionBar.cs#L18)
- **Line:** 18 (`EmptyAlpha = 0.4f`)
- **Issue:** At alpha 0.4, white over the slot fill `#4C5058` composites to 2.73:1. AC-13 requires a dim (alpha < 1), not this much. The slot stays tappable (FR-06 still publishes at 0), so its label is live text.
- **What the User Sees:** All eight potion slots start with a barely visible "0". Since nothing fills the counts yet, that is every slot today.
- **Authority:** WCAG 2.1 SC 1.4.3; `CardPalette.MinLabelContrast`; spec AC-13 (dim, alpha < 1).
- **Recommendation:** `private const float EmptyAlpha = 0.4f;` → `0.7f`. That gives 4.95:1 and is still visibly dimmer than a full count (8.08:1).
- **Resolution:** ✅ FIXED — 2026-10-31, /webkit-fix: `EmptyAlpha` 0.4 → 0.7, 4.95:1 (`QuickPotionBar.cs:20`). Test: `Assets/Tests/EditMode/UI/HudDesignTests.cs:256` `EmptyPotionCount_IsDimmedButStillMeetsLabelContrast` (passes; the constant was already changed when the new tests first ran, so it was not observed failing — at 0.4 it computes 2.73:1).

#### Finding #7

- **Finding:** Tokens — the slot fill is hard-coded four times, and the new top-HUD colours bypass `CardPalette`
- **File:** [`shaiya-mobile/Assets/Editor/ScaffoldBuilder.cs`](../../../../shaiya-mobile/Assets/Editor/ScaffoldBuilder.cs#L273)
- **Line:**
  - `(0.298f, 0.314f, 0.345f, 0.85f)` at `ScaffoldBuilder.cs:188, 273, 427` and `CombatActionWheel.cs:73`, beside the named `HudStyleBuilder.SlotReadyFill` (`HudStyleBuilder.cs:49`).
  - Raw new colours at `CardUIPrefabBuilder.cs:97` (portrait gold), 139 (target red), 191 (map background), 205 (compass); `HudStyleBuilder.cs:41` (`PortraitFrameColor`, same gold, a second copy); `CombatActionWheel.cs:76` (amber).
- **Issue:** T00003 introduced `CardPalette` so colours live in one measured place. R00001 adds six colours outside it and repeats the slot fill instead of referencing it. The map background carries text (compass, Finding #3) but is not in `LabelBearingSurfaces`, so `CardPaletteContrastTests` never checks it.
- **What the User Sees:** Nothing yet. The next restyle that changes `SlotReadyFill` leaves the Auto, page, utility and potion buttons on the old grey, so the cluster shows two greys. The portrait gold already has two copies.
- **Authority:** `ui-design.md` §1 ("never invent a styling pattern"; use the existing design variables); `CardPalette.cs:63-79`; T00002 Design-System Drift (one palette).
- **Recommendation:**
  - Make `HudStyleBuilder.SlotReadyFill` `public` and use it in `ScaffoldBuilder.cs:188, 273, 427`.
  - Add `CardPalette.PortraitFrame`, `TargetAccent`, `MapSurface` and `CompassNorth`. Use them in `CardUIPrefabBuilder` and `HudStyleBuilder.cs:41`, and add `("MapSurface", MapSurface)` to `LabelBearingSurfaces` for the compass and labels.
  - `CombatActionWheel.cs:73, 76` stay serialized fields (Input can't reference UI; see Drift).
- **Resolution:** ✅ FIXED — 2026-10-31, /webkit-fix: `CardPalette` gains `PortraitFrame`, `TargetAccent`, `MapSurface`, `CompassNorth` (`CardPalette.cs:65-77`), and `PortraitFrame` / `MapSurface` join `LabelBearingSurfaces` (`:92-93`); `CardUIPrefabBuilder` and `HudStyleBuilder` use them; `HudStyleBuilder.SlotReadyFill` is public and replaces the three literals in `ScaffoldBuilder`. `CombatActionWheel.cs:73, 76` stay serialized fields (Input cannot reference UI — see Drift). Test: `CardPaletteContrastTests.EveryLabelBearingSurface_MeetsWcagAa` now covers the two new surfaces (passes).

### LOW

None.

### INFO

- **Observation:** Specification clarification required: the eight potion buttons are identical grey circles with only a count. Nothing tells HP from MP from SP potions, and spec 1.1 FR-06 / §4 give no ticket the potion icons; skill icons are T00006, art is T00004. Decide in `/webkit-specify` whether the potion bar carries a placeholder type mark (e.g. a coloured rim per resource) or waits for T00004.
- **Observation:** Specification clarification required: FR-09 / EC-08 sanction placeholder text, so the target frame always shows "Bulbous Eye Fox · Lv. 70" with a full red bar even when nothing is targeted. Players read it as a real target. Hiding `TargetFrame` until a target exists would be a requirement change for `/webkit-specify`.
- **Observation:** Dark mode — N/A. This is a game HUD over a 3D scene with no theme switch. The equivalent risk is backdrop variance, covered by Finding #4.
- **Observation:** Not run: no rendered check. This is a Unity client with no browser surface. Every number here is computed from the builder values and the serialized prefab rects on the support matrix's worst-case device (`CanvasMetrics.cs:36`) and the 2340 × 1080 reference phone, not observed on hardware. A device or Device Simulator pass at 1080 × 1920 portrait and 1920 × 1080 landscape would confirm #1 and #2 in a minute.
- **Observation:** Not reviewed: `Cards/CharacterSheetCard.prefab`, `Cards/ItemMallCard.prefab`, `Components/ItemSlot.prefab` and `VirtualJoystick.prefab`. They are regenerated by the builders, and R00001 did not change the card-building code they come from, only the StatusHud section of `CardUIPrefabBuilder`.

---

## What's Already Working

- **The cluster follows T00002's visual language.** `HudStyleBuilder.RestyleWheel` and the utility/potion loop (`HudStyleBuilder.cs:310-325`) give every new button the round Knob sprite and the dark outline. The new controls sit beside the T00002 slots without looking bolted on.
- **The Auto state is clear at a glance:** amber against the grey fill is **4.48:1** (> 3:1 for a graphical state, SC 1.4.11), and idle `AUTO` text is **8.08:1**. Only the active caption fails (#3).
- **Touch feedback is consistent.** `TouchScaleFeedback` is on every new wheel, utility and potion button (`ScaffoldBuilder.cs:276, 430`), matching T00002's slots.
- **The top menu uses the token layer.** Menu buttons use `CardPalette.SurfaceControl` and `CardPalette.TextPrimary` (`CardUIPrefabBuilder.cs:342, 355`) and keep the 48 dp / 8 dp floor (`CardTouchTargetTests`).
- **The player level is legible on its gold badge:** white on `(0.55, 0.42, 0.18)` is **4.92:1**.
- **The thumb cluster is measured, not eyeballed.** The arc, button block and potion grid clear 30 dp edges and 8 dp gaps in both orientations, enforced by `TouchTargetTests.R00001_WheelUtilityAndPotionBars_…`.

---

## Design-System Drift

- `Assets/Scripts/UI/CardPalette.cs` (the token layer, in the **UI** assembly) vs `Assets/Scripts/Input/CombatActionWheel.cs:73, 76` (HUD colours in the **Input** assembly, which cannot reference UI: spec D-03, `UI.asmdef` → `Input`). The wheel can never use the palette where it lives, so its colours are copied as serialized literals.
  - **Which should change:** the palette's location. Move the colour constants to `Core` (both `Input` and `UI` reference it), or into the `ShaiyaTheme` asset T00002's drift note proposed. This is a `/webkit-refactor` or `/webkit-specify` decision, not this ticket's fix.
- `HudStyleBuilder.cs:24-58` (private HUD style constants, editor-only) vs `CardPalette.cs` (runtime tokens): two palettes, one per earlier ticket. **Which should change:** `HudStyleBuilder`'s colours should read from the shared palette once it lives in `Core`.

---

## Modern Enhancement Ideas

- **Grounded on:** 2026-10-31, via the web searches "TextMeshPro underlay outline text readability over 3D game scene HUD" and "mobile MMORPG HUD design auto battle toggle portrait landscape layout 2026". The searches mostly returned Unity TMP shader documentation and older mobile-HUD write-ups, not 2026-specific guidance.
- **Design concept read as:** a one-thumb combat cockpit. Glanceable state (HP, target, Auto, cooldowns) over a moving 3D world, with nothing hiding the play field.

### Idea #1 — An SDF underlay preset for all HUD text over the world

- **Why:** Backing plates (#4) fix the frames, but floating text (damage numbers, names later) can't always have a plate. TMP's distance-field shaders support an underlay drawn behind the glyphs, and the Overlay variant always renders on top. A soft dark underlay keeps white text readable over any terrain without a box. Changing it in code needs `UpdateMeshPadding()` (Unity TMP docs).
- **Sketch:** a material preset `Assets/Fonts/HUD-Underlay.mat` (shader `TextMeshPro/Mobile/Distance Field`, `_UnderlayColor (0,0,0,0.8)`, `_UnderlayDilate 0.4`, `_UnderlaySoftness 0.2`, `_UnderlayOffsetY -0.5`); in the builders `label.fontSharedMaterial = hudUnderlay; label.UpdateMeshPadding();`
- **Migration Cost:** 1 new material asset plus one line per label builder (~8 sites in 2 builders); additive and incremental.

### Idea #2 — One responsive layout component for every HUD group

- **Why:** `QuickPotionBar` already holds landscape and portrait positions, and Finding #1 asks `StatusHud` for the same. A porting write-up notes that MMORPG players hold phones in portrait and tablets in landscape, so a fixed layout breaks one or the other; their answer was a responsive anchor system. One component with per-orientation poses replaces bespoke code in each widget.
- **Sketch:** `[Serializable] struct RectPose { public Vector2 anchor, pivot, position, size; }` and `public class OrientationLayout : MonoBehaviour { [SerializeField] RectTransform[] m_Targets; [SerializeField] RectPose[] m_Landscape, m_Portrait; void OnRectTransformDimensionsChange() { /* apply when the aspect flips */ } }`
- **Migration Cost:** 1 new component (UI assembly); adopt it in `StatusHud` first, then move `QuickPotionBar`'s two arrays onto it. Incremental.

### Idea #3 — A second, non-colour channel for "Auto is running"

- **Why:** Auto-battle is a mode the player leaves running, so its state should be readable in peripheral vision, not only by hue. A slow-rotating ring on the button (stopped when the platform's reduced-motion setting is on) reads as "working" in the way the cooldown sweep reads as "waiting". A HUD redesign case study credits non-colour state cues with fewer mis-taps (portfolio source, not independent data).
- **Sketch:** child `Image "AutoRing"` (Knob sprite, `Filled` / `Radial360`, `fillAmount 0.25`, amber, `raycastTarget false`), shown only while `AutoAttackEnabled`, rotated by `transform.Rotate(0, 0, -90f * Time.unscaledDeltaTime)` in `Update` (allocation-free).
- **Migration Cost:** 1 prefab child via `ScaffoldBuilder`, plus ~12 lines in `CombatActionWheel`; additive.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings open; Findings #1–#7 fixed in fix pass v1.1.

<!-- Run history -->
- v1 — 2026-10-31 — 1 CRITICAL (portrait top HUD overlap), 4 HIGH (16:9 target/menu overlap, AUTO and compass contrast, unbacked labels, sub-12 dp text), 2 MEDIUM — CHANGES REQUIRED
