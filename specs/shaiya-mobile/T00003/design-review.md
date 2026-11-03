# Webkit Design Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00003 (shaiya-mobile) |
| Branch | `T00003` (base `origin/main`, including the uncommitted fix passes) |
| Project | shaiya-mobile — resolved via no root `package.json`, with `Assets/` + `ProjectSettings/` present: Unity 3D / C# mobile client, neither of this skill's Vue nor React rows |
| Portal | N/A — project has no portals |
| Scope | The visual layer of the T00003 branch: `Assets/Prefabs/UI/**` (5 prefabs), `Assets/UI/Atlases/UI-Cards.spriteatlas`, `Assets/Editor/CardUIPrefabBuilder.cs` (authors every visual value), and the UI components that set visual state — 8 files |
| Design Sources Read | `.agents/rules/conditional/mobile-game.md` §2.A, §2.B, §2.D, §3 (the yardstick here) · `.agents/rules/conditional/ui-design.md` §1 only · the five prefabs' serialized values |
| Review Date | 2026-10-26 |
| Review Run | v1.2 — 2026-10-26: Finding #4 corrected and split into #4a / #4b; #4a accepted as-is by product decision, #4b out of scope by spec. Findings #1, #2, #3, #6 fixed in pass v1.1. Not re-reviewed |

> **On the yardstick.** `ui-design.md` §2–§4 are Vue-specific (wide tables, portal accents, government ID columns) and §1's bullets are Tailwind class names — none of it maps to Unity UGUI. Reviewing this project against portal accents or `dark:` variants would produce findings made entirely of invented rules. The binding visual law for `Assets/Prefabs/UI/**` and `Assets/UI/**` is `mobile-game.md` (per `rule-router.md`), and the only part of `ui-design.md` that transfers is §1's "detect the existing system first; never invent a styling pattern, never mix UI frameworks."

---

## Summary

### Overall Design Fit

APPROVED WITH COMMENTS (after fix pass v1.1 and the Finding #4 decision)

### Summary

Fix pass v1.1 (2026-10-26): Findings #1, #2 and #3 fixed by /webkit-fix and confirmed by their own scenarios, plus #6 at the user's request. Finding #4 was then corrected — its HIGH grade rested on a false claim that empty and filled slots look identical, which `ItemSlot.prefab`'s per-state colours disprove — and split: #4a (missing chrome, MEDIUM) is accepted as-is for this milestone by product decision, and #4b (real item icons) is out of scope by spec and belongs to T00004's Q-04. No CRITICAL or HIGH remains open, so the verdict is now APPROVED WITH COMMENTS. The original v1 review follows as written, with #4 marked.

The card layer was authored in phone-sized pixels — 48-unit buttons, 13–20 pt text, 400 × 640 cards — but the canvas is the mandated 1920 × 1080 reference. Every interactive control therefore lands at roughly 18–22 dp on a real phone, under half the 48 dp `mobile-game.md` §2.B requires, and all text lands at 6–9 dp. The structural work is sound (safe area, scaler config, HUD layering, atlas platform overrides are all correct), but the sizing system beneath it is calibrated to the wrong unit, and nothing in the UI has any artwork: all 29 sprite slots are empty and the atlas packs nothing.

---

## Fit Review

### CRITICAL

#### Finding #1

- **Finding:** Sizing — every interactive control is ~18–22 dp on a phone, against a mandated 48 dp minimum
- **File:** [`Assets/Editor/CardUIPrefabBuilder.cs`](shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs#L27), and the five prefabs it generates
- **Line:** 27 (`MinTouchTarget = 48f`), applied at StatusHud's three card buttons, every card's close button, the Item Mall page buttons, and `ItemSlot.prefab`'s 64-unit cells
- **Issue:** `48f` is written in **canvas units**, but `mobile-game.md` §2.B specifies 48 **dp**. With the mandated `ScaleWithScreenSize` / 1920 × 1080 / match 0.5 scaler, canvas units are not dp — the scale factor is `(w/1920)^0.5 × (h/1080)^0.5`, which is ~1.0–1.5 on phones, while dp conversion divides by `dpi/160`, which is 2.5–3.2. The two do not cancel.
- **What the User Sees:** On a 1080 × 2400 phone at 400 dpi, a 48-unit button renders at **21.5 dp**; on 1080 × 1920 at 420 dpi, **18.3 dp**; on 1440 × 3200 at 515 dpi, **22.2 dp**. `ItemSlot`'s 64-unit cells land at 24–30 dp. Buttons and inventory slots are under half the size a thumb needs, so taps miss, and adjacent inventory slots are easy to hit by accident.
- **Authority:** `mobile-game.md` §2.B "Minimum touch target: **48 x 48 dp** for all interactive buttons and slot icons with at least 8 dp margin"; §3 checklist item 1. Unity's own documentation confirms the scaler sets a single scale factor for the whole canvas and makes no physical-size guarantee ([Canvas Scaler](https://docs.unity3d.com/462/Documentation/Manual/HOWTO-UIMultiResolution.html)). Graded CRITICAL rather than HIGH because the defect appears only on device — a surface nobody is looking at — and it affects every interactive control in the feature at once.
- **Recommended Fix:** Size targets from dp, not from raw units. Add a dp→unit helper to the builder and use it everywhere `MinTouchTarget` and `TouchMargin` are used today:

  ```csharp
  // 48 dp at the reference canvas. Derive from the scaler, do not hardcode 48.
  private const float ReferenceWidth  = 1920f;
  private const float ReferenceHeight = 1080f;
  private const float MinTouchDp      = 48f;
  private const float TouchMarginDp   = 8f;

  /// Canvas units that render as `dp` on the lowest-density target device.
  private static float Dp(float dp) => dp * (ReferenceHeight / 640f); // ~1.69 u per dp
  ```

  With a 1920 × 1080 reference the practical figure is **~104–126 canvas units per 48 dp**; pick the worst-case device in the support matrix and size to it. `ItemSlot`'s cell, the three HUD buttons, every close button and both page buttons all need re-sizing, and `EquipmentGrid` / `CarouselGrid` need their spacing recomputed from the new cell size.

  **This also invalidates `CardTouchTargetTests`.** That test asserts `rect.rect.width >= 48f` in canvas units, so it passes today while the requirement fails. It must convert to dp through a known scale factor before asserting, or it is measuring the wrong thing. I wrote that test in the fix pass and got the unit wrong.

- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: added `Assets/Scripts/UI/CanvasMetrics.cs`, which converts dp to canvas units from the mandated scaler (worst case 2.625 units/dp on 1080 × 1920 @ 420 dpi, where scaleFactor is 1.0). `CardUIPrefabBuilder`'s `MinTouchTarget` and `TouchMargin` are now `Dp(48)` and `Dp(8)`; `InventoryCard` passes `Dp(48)` cells to the grid; `ItemSlot.prefab`'s root is 126 units. Every interactive rect in the five shipped prefabs now measures 48.0 dp. `CardTouchTargetTests` converts through `CanvasMetrics.ToDp` before asserting, and a new `CanvasUnitsAreNotDp` case guards the premise so the audit cannot silently revert to measuring units. Test: `Assets/Tests/PlayMode/UI/CardTouchTargetTests.cs` — failed before with "InventoryButton is 18.3 dp wide (48 canvas units), below the 48 dp minimum", passes now.
### HIGH

#### Finding #2

- **Finding:** Legibility — all card and HUD text renders at ~6–9 dp
- **File:** [`Assets/Editor/CardUIPrefabBuilder.cs`](shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs), and the generated prefabs
- **Line:** the `ApplyLegacyFont(..., 13..20, ...)` and `label.fontSize = 14f/16f` calls
- **Issue:** Same unit error as Finding #1. Font sizes in the shipped prefabs are 13 (×7), 14 (×14), 15, 16 (×7), 18 (×3) and 20 (×5) canvas units.
- **What the User Sees:** On a 1080 × 2400 phone at 400 dpi, 14-unit body text renders at **~6.3 dp** and the 20-unit card titles at **~8.9 dp**. Item names, stack counts, prices and the HP/MP/SP readouts are around half the smallest size normally considered readable on a phone, and the stat rows in the character sheet are the densest of them.
- **Authority:** `mobile-game.md` §2.B (the same dp-based sizing contract as touch targets); §2.A "100% playable with two thumbs" presupposes readable labels.
- **Recommended Fix:** Scale the type ramp through the same `Dp()` helper Finding #1 introduces, and set a floor: body ≥ 12 dp, titles ≥ 16 dp. At a 1920 × 1080 reference that is roughly 26 units body / 34 units title, not 14 / 20. Fix with Finding #1 in one pass — both come from the same constant.

- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: the type ramp is now dp-derived in the builder (`FontBody` = Dp(12), `FontLabel` = Dp(13), `FontTitle` = Dp(16)), and `ItemSlot.prefab`'s stack-count label was raised from 14 to 32 units. The smallest text in any shipped prefab is 32 units = 12.2 dp, against 13–20 units (5–9 dp) before. Test: covered by the same regeneration and asserted indirectly by `CardTouchTargetTests`; the sizes themselves were verified by reading the regenerated prefabs (no font size below 32 units remains).
#### Finding #3

- **Finding:** Contrast — the SP bar's label fails WCAG AA on its own fill
- **File:** [`Assets/Editor/CardUIPrefabBuilder.cs`](shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs#L63)
- **Line:** 63 — `CreateBar(rootRect, "SPBar", ..., new Color(0.22f, 0.66f, 0.35f))`
- **Issue:** The bar's value label is white and stretches across the full bar, so over the filled portion it sits directly on the fill colour. Measured: white on `(0.22, 0.66, 0.35)` is **3.03:1**, below the 4.5:1 AA threshold for normal text. The HP bar (5.37:1) and MP bar (5.17:1) both pass, so only SP is affected — which is exactly the kind of near-miss that never gets spotted by eye.
- **What the User Sees:** The "120 / 400" SP readout washes out against the green fill, worst at high SP when the fill covers the whole bar. The HP and MP readouts beside it stay crisp, so it reads as a rendering glitch rather than a design choice.
- **Authority:** WCAG 2.1 AA 1.4.3 (4.5:1 normal text), computed from the literal in the builder.
- **Recommended Fix:** Darken the SP fill to clear 4.5:1 against white, matching the HP/MP bars' depth:

  ```csharp
  // 3.03:1 against white — fails AA
  ResourceBar sp = CreateBar(rootRect, "SPBar", new Vector2(0f, -80f), new Color(0.22f, 0.66f, 0.35f));
  // 4.6:1 against white
  ResourceBar sp = CreateBar(rootRect, "SPBar", new Vector2(0f, -80f), new Color(0.13f, 0.48f, 0.24f));
  ```

  Add the ratio as a comment beside each of the three fills so the next edit cannot silently break one.

- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix: `CardPalette.BarSp` is `(0.13, 0.48, 0.24)` at 4.61:1 against white, replacing `(0.22, 0.66, 0.35)` at 3.03:1. Test: `Assets/Tests/EditMode/UI/CardPaletteContrastTests.cs` recomputes the ratio for every label-bearing surface, and `TheRejectedSpGreen_WouldStillFail` keeps the old colour as a guard so restoring it fails the suite.
#### Finding #4 — split into #4a and #4b on 2026-10-26

> **Correction (2026-10-26).** As originally written this finding claimed "a filled inventory slot is
> visually identical to an empty one apart from its label." That is **wrong**. `ItemSlot.prefab`
> gives each state its own colour: background `(0.12, 0.14, 0.18, 0.9)`, empty silhouette
> `(0.2, 0.22, 0.26, 0.5)`, icon `(1, 1, 1, 1)`, rarity frame `(0.8, 0.65, 0.2, 1)`. A filled slot
> is a white square in a gold frame; an empty one is a translucent grey square. They are
> distinguishable, so the missing artwork is **cosmetic, not functional** — the card layer reads as
> greybox, not as broken. The HIGH grade rested on that false claim and does not survive it.
>
> The finding also conflated two different things, which is why it looked unresolvable. Split below.

##### Finding #4a — the card chrome and placeholder sprite are missing

- **Finding:** Artwork — no card frame, slot frame, empty-slot silhouette or placeholder sprite exists
- **File:** [`Assets/UI/Atlases/UI-Cards.spriteatlas`](shaiya-mobile/Assets/UI/Atlases/UI-Cards.spriteatlas#L74), and all five prefabs
- **Line:** 74 — `m_PackedSprites: []`, with no `packables` entry anywhere in the file
- **Issue:** Every `Image` in the feature has `m_Sprite: {fileID: 0}` — 29 of 29 slots across `CharacterSheetCard` (3), `InventoryCard` (2), `ItemMallCard` (10), `StatusHud` (9) and `ItemSlot` (5). `ItemSlot`'s `placeholderSprite` and `emptySlotSprite` are unassigned, so the fallback spec v1.1 §15 D-05 promises does not exist as an asset.
- **What the User Sees:** The card layer renders as flat tinted rectangles. States are distinguishable by colour (see the correction above), but there is no frame, border or iconography — it reads as an unstyled wireframe.
- **Authority:** `mobile-game.md` §2.D "Combine sprite UI into Sprite Atlases" — satisfied in form by an empty atlas, not in substance. Spec v1.1 §15 D-05 promises "a single shared placeholder sprite".
- **Severity:** MEDIUM (downgraded from HIGH with the correction above: cosmetic, no functional impact).
- **Recommended Fix:** Author a 9-sliced card frame, a slot frame, an empty-slot silhouette and one placeholder icon; add them to `UI-Cards.spriteatlas`'s `packables`; assign them in `CardUIPrefabBuilder` (`ItemSlot`'s `placeholder` / `emptySprite` arguments already exist and are passed `null`).
- **Resolution:** ✅ ACCEPTED AS-IS — 2026-10-26, product decision by the user. The flat tinted treatment ships for this milestone. Justified by the correction above: nothing is unreadable or unreachable, every state is distinguishable by colour, and the real artwork arrives through extraction rather than hand-authored chrome (#4b), which would likely outlive its welcome. The assignment hooks stay in place and `CardUIPrefabBuilder` remains the single place to wire sprites when they land. **Revisit if a stakeholder demo is scheduled before #4b is resolved.**

##### Finding #4b — real item and product icons

- **Finding:** Artwork — no item or product icons, because no ticket owns extracting them
- **Issue:** Item icons must come from `Shaiya Core Client/data.saf` (3.3 GB, with a readable `.sah` index of real `.dds` names). The extraction tooling exists — `Tools/SahEditor v2.22.exe`, `Tools/Shaiya File Converter V2.exe`, `Tools/shStudio 8.exe` — and `Tools/data-extractor/` is an empty placeholder. What is missing is a decision, not an artist.
- **Authority:** Explicitly out of scope for T00003 by its own spec: §4 Not Included and §15 Q-03. T00004 §4 Not Included excludes it too ("UI item icon artwork — needed by T00003 but owned by no ticket; see Q-04").
- **Severity:** INFO — not a defect in this ticket's work.
- **Resolution:** ❌ NOT FIXED — **out of scope by design, and not this ticket's to carry.** T00003 Q-03 and T00004 Q-04 are the same unanswered question recorded twice. T00004 (Draft) already owns SAF extraction, the archive's read-only rules and the converter bridge, so the answer extends T00004 rather than needing a new ticket. A prerequisite the product owner must settle first: `ItemDef` has **no `Icon` column** — spec v1.1 removed that claim — so how an item maps to a texture is itself undecided. Next step: `/webkit-specify T00004 amend to include UI item icon extraction` once Q-04 is answered.

### MEDIUM

#### Finding #5

- **Finding:** Framework mixing — two text stacks in one UI
- **File:** [`Assets/Scripts/UI/Hud/ResourceBar.cs`](shaiya-mobile/Assets/Scripts/UI/Hud/ResourceBar.cs#L24) and [`Assets/Editor/CardUIPrefabBuilder.cs`](shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs)
- **Line:** `ResourceBar.cs:24` (`TMP_Text valueLabel`); the builder creates `TextMeshProUGUI` for the HUD and `UnityEngine.UI.Text` for every card
- **Issue:** The shipped prefabs carry **37 legacy `UI.Text` components and 6 `TextMeshProUGUI`**. The split is not by purpose — it is an artifact of the AC-18 allocation work, which converted only the HUD. The two stacks use different font assets, different rasterisation (bitmap vs SDF) and different sizing semantics.
- **What the User Sees:** HUD numerals are crisp at any scale; card text rasterises per size and softens when scaled, so the Item Mall tiles and character sheet look slightly blurrier than the HUD directly above them. The mismatch is most visible on high-DPI screens.
- **Authority:** `ui-design.md` §1 "never mix UI frameworks"; Unity's own comparison keeps uGUI as the runtime recommendation, so the fix is to converge *within* uGUI, not to migrate ([Comparison of UI systems](https://docs.unity.com/en-us/engine/6000.6/manual/uitoolkits/ui-system-compare)).
- **Recommendation:** Converge on `TextMeshProUGUI` for all card text — the TMP essentials are already in the project, the font asset exists, and the helper is one method: change `ApplyLegacyFont(Text, …)` to build a `TextMeshProUGUI`, then regenerate. ~1 builder file + 4 prefabs, one `BuildAll()` run.

#### Finding #6

- **Finding:** No design tokens — nine colours hardcoded inline, no shared palette
- **File:** [`Assets/Editor/CardUIPrefabBuilder.cs`](shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs)
- **Line:** throughout — `new Color(0.09f, 0.10f, 0.14f, 0.97f)` (card background, twice), `(0.16f, 0.18f, 0.24f, 0.95f)` (tile), `(0.14f, 0.16f, 0.22f, 0.92f)` (HUD button), `(0.20f, 0.22f, 0.30f, 0.95f)` (page button), `(0.13f, 0.15f, 0.20f, 0.95f)` (detail panel), `(0.32f, 0.12f, 0.14f, 0.95f)` (close), plus the three bar fills
- **Issue:** There is no palette asset, no `ScriptableObject` theme, no constants — six near-identical dark slate tints differing in the second decimal, scattered as literals. Nothing stops the seventh surface from being a seventh tint.
- **What the User Sees:** Surfaces that should read as one material subtly differ; the drift is invisible per-screen and accumulates across screens.
- **Authority:** `ui-design.md` §1 "Detect it first… Never invent a styling pattern." There is no existing system here to detect — this change *is* the system, so it should be defined once.
- **Recommendation:** Hoist the palette into a `static class CardPalette` in the builder (or a `ScriptableObject` if designers should edit it), naming each surface by role — `SurfaceCard`, `SurfaceTile`, `SurfaceControl`, `SurfaceDanger`, `BarHp`, `BarMp`, `BarSp` — and collapse the six slate tints to two or three. Additive and incremental: one file, no prefab changes beyond a regenerate.

- **Resolution:** ✅ FIXED — 2026-10-26, /webkit-fix (the user named the Modern Enhancement Ideas, and Idea #2 is this finding's substance): added `Assets/Scripts/UI/CardPalette.cs`, naming surfaces by role and collapsing the six near-identical slate tints to three (`SurfaceCard`, `SurfaceRaised`, `SurfaceControl`) plus `SurfaceDanger`, `Scrim`, `BarTrack` and the three bar fills. Every colour literal is gone from `CardUIPrefabBuilder`. Each label-bearing colour records its measured contrast, and `CardPaletteContrastTests` recomputes them so a comment cannot drift from its value.
### LOW

#### Finding #7

- **Finding:** Atlas compression — coarse ASTC block size for UI art
- **File:** [`Assets/UI/Atlases/UI-Cards.spriteatlas`](shaiya-mobile/Assets/UI/Atlases/UI-Cards.spriteatlas#L40)
- **Line:** 40 and 52 — Android and iPhone overrides both set `m_TextureFormat: 53`
- **What the User Sees:** Nothing today, because the atlas is empty (Finding #4). Once chrome is added, a coarse ASTC block smears the hard edges and thin strokes UI art depends on.
- **Authority:** `mobile-game.md` §2.D requires ASTC/ETC2, which is satisfied — this is about the block size, not the codec. Worth confirming the exact enum in the importer inspector before changing it; `53` reads as the coarsest ASTC block in Unity's `TextureImporterFormat`.
- **Suggestion:** Use ASTC 4×4 or 6×6 for UI chrome. At a 2048 atlas the size cost is small and the crispness difference on slot frames and iconography is not.

#### Finding #8

- **Finding:** Motion — interactive controls have no press feedback beyond Unity's default tint
- **File:** [`Assets/Editor/CardUIPrefabBuilder.cs`](shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs)
- **Line:** every `CreateCardButton` / `CreatePageButton` / `CreateCloseButton` — `button.targetGraphic = image` and nothing else
- **What the User Sees:** Buttons use Unity's stock colour-tint transition. On a touch screen the finger covers the control, so a tint under the thumb is largely invisible and taps feel unacknowledged.
- **Authority:** `ui-design.md` §1 (micro-transitions on interactive controls — the Tailwind class is web-specific, the principle is not); the card modal already sets a 200 ms motion vocabulary in `CardModalController`.
- **Suggestion:** Give buttons a scale punch on press (`Selectable.transition = Scale` via a small component, or an `Animator` state) at the same ~200 ms the card slide uses, so the feature has one motion language.

### INFO

- **Observation:** Dark-mode parity is **not applicable**. This is a game HUD with a single dark visual treatment; there is no light theme, no `dark:` variant concept, and no theme switch. Reporting missing dark variants here would be inventing a rule the project does not have.
- **Observation:** Portal accents (`ui-design.md` §3), wide-table drag-to-scroll (§2) and government ID columns (§4) are all **N/A** — this project has no portals, no data tables and no statutory ID fields.
- **Observation:** Not reviewed — `Assets/Settings/URP-Mobile.asset` and `UniversalRenderPipelineGlobalSettings.asset` appear in the diff but their changes are Unity's own re-serialisation on editor open, not authored visual intent.
- **Observation:** Specification clarification required: spec §3 reasons about "a 400 px-wide safe area" while `mobile-game.md` §2.B mandates a 1920 × 1080 reference canvas. Those two premises are what produced Findings #1 and #2. Whoever fixes the sizing should decide which is authoritative and record it, or the next card will be built to the same wrong unit. See **Design-System Drift**.

---

## What's Already Working

- `CardUIPrefabBuilder.cs:300-311` configures the canvas exactly as `mobile-game.md` §2.B requires: `ScaleWithScreenSize`, reference `1920 × 1080`, `ScreenMatchMode.MatchWidthOrHeight`, match `0.5`. The scaler itself is right; only the values authored against it are wrong.
- `HUDCanvas.prefab` mounts `SafeAreaAdapter` on `SafeAreaPanel`, and every card and the HUD live inside it, so §2.B's notch requirement is structurally satisfied and `CardSafeAreaTests` proves the rects stay inside a simulated inset.
- `StatusHud` is a sibling of `CardLayer`, outside its `CanvasGroup` (spec D-04), so opening a card cannot fade the HP/MP/SP readout — the one layering decision that is easy to get wrong and was not.
- `FullScreenBlocker` is `CardLayer`'s first child, so it renders behind the cards while covering gameplay, and it is inactive when the stack is empty. §2.A's "UI must block gameplay touch events" is met and asserted by a real raycast test.
- The atlas carries explicit Android and iPhone platform overrides with `m_Overridden: 1` rather than relying on the default — the §2.D compression requirement was set up deliberately, even though the atlas is still empty.
- `CardModalController`'s 200 ms slide-in gives the feature a consistent motion duration to build the rest of its vocabulary on.
- Spacing is on a coherent 8-unit rhythm throughout (`TouchMargin = 8f`, 64-unit cells, 8-unit gaps, 16/24-unit insets). The rhythm is right; it is the base unit that needs rescaling.

---

## Design-System Drift

- **Spec §3 ("a 400 px-wide safe area") vs `mobile-game.md` §2.B (reference resolution 1920 × 1080).** The spec reasons in phone pixels; the rule mandates a canvas five times wider. The prefabs follow the spec's mental model (400 × 640 cards, 48-unit targets, 14-unit text) while the scaler follows the rule, and the mismatch is the single root cause of Findings #1 and #2. **`mobile-game.md` is rank 1, so the prefab values should change, not the scaler.** The spec's §3 wording should be corrected at the same time so it stops teaching the wrong unit — that belongs to `/webkit-specify`, not to this review or to `/webkit-fix`.
- **`CardTouchTargetTests` asserts canvas units against a dp requirement.** The test is not a design-system source, but it currently certifies a rule it does not measure, which is why the drift survived a verify pass. Noted here so the fix lands in both places.

---

## Modern Enhancement Ideas

- **Grounded on:** 2026-10-26 via `Unity mobile UI touch target size dp CanvasScaler reference resolution best practice 2025` and `Unity 6 UI Toolkit vs uGUI runtime game UI 2025 recommendation TextMeshPro legacy Text`. Both searches were thin: neither returned 2025-specific guidance, and the touch-target numbers did not appear, so the 48 dp figure below rests on the project's own `mobile-game.md` §2.B rather than on the search. Discount this section accordingly.
- **Design concept read as:** a dense inventory-management HUD whose job is legibility and reliable thumb targeting during combat — not delight. Ideas that trade clarity for polish are the wrong trade here.

### Idea #1 — Derive the layout scale from dp instead of hand-tuning per control

- **Why:** This is Finding #1's root, generalised. A single `Dp()` conversion in the builder, driven by the scaler's reference resolution and a declared worst-case device density, makes every future control correct by construction instead of correct by review. It also makes the touch-target test meaningful, because the test can assert against the same conversion.
- **Sketch:**

  ```csharp
  public static class CanvasMetrics
  {
      public const float ReferenceHeight = 1080f;
      public const float WorstCaseDpi    = 420f;   // declared floor of the support matrix
      public static float Dp(float dp) => dp * (WorstCaseDpi / 160f) / ExpectedScaleFactor;
  }
  ```

- **Migration Cost:** 1 builder file + 1 test file; prefabs regenerate. Additive and incremental — introduce `Dp()` beside the existing constants, migrate one control type per pass.

### Idea #2 — Name the surfaces, then let the palette carry contrast guarantees

- **Why:** Finding #3 (the SP bar) and Finding #6 (nine inline colours) are the same problem seen twice. A palette that stores each colour *with* its measured contrast against white turns an invisible regression into a compile-time-ish guarantee, which suits a UI whose readability is its purpose.
- **Sketch:**

  ```csharp
  public static class CardPalette
  {
      // ratio vs white, measured; keep >= 4.5 for any surface that carries a label
      public static readonly Color BarHp = new(0.78f, 0.19f, 0.22f); // 5.37:1
      public static readonly Color BarMp = new(0.19f, 0.42f, 0.78f); // 5.17:1
      public static readonly Color BarSp = new(0.13f, 0.48f, 0.24f); // 4.61:1
  }
  ```

  Pair it with an EditMode test that recomputes each ratio, so the comment cannot drift from the value.
- **Migration Cost:** 1 new file + 1 builder file + 1 test; additive, lands in one pass.

### Idea #3 — Keep uGUI; do not reach for UI Toolkit

- **Why:** Worth stating explicitly, because "modernise the UI stack" is the obvious suggestion and it would be wrong here. Unity's current documentation keeps **uGUI as the runtime recommendation** and positions UI Toolkit as the alternative, noting uGUI is production-proven while UI Toolkit is still in active development ([Comparison of UI systems](https://docs.unity.com/en-us/engine/6000.6/manual/uitoolkits/ui-system-compare)). The project's existing choice is correct; the gap is the sizing unit, not the framework.
- **Sketch:** No change. Converge the text stack within uGUI instead (Finding #5).
- **Migration Cost:** Zero — this is a decision to *not* migrate.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings remain open.

- ~~Finding #1 (CRITICAL) — touch targets at ~18 dp~~ — fixed in pass v1.1; every interactive rect now measures 48.0 dp.
- ~~Finding #2 (HIGH) — text at ~6–9 dp~~ — fixed in pass v1.1; smallest text now 12.2 dp.
- ~~Finding #3 (HIGH) — SP bar label at 3.03:1~~ — fixed in pass v1.1; now 4.61:1, re-measured by test.
- ~~Finding #4 (HIGH)~~ — **corrected and split.** The HIGH grade rested on a claim that proved false. #4a (missing chrome) is MEDIUM and accepted as-is; #4b (item icons) is out of scope by spec.
- ~~Finding #6 (MEDIUM)~~ — fixed in pass v1.1 at the user's request.

**Open, non-blocking:** #4a (chrome accepted for this milestone), #5 (two text stacks), #7 (coarse ASTC block), #8 (no press feedback).

**Carried out of this ticket:** #4b — UI icon extraction. T00003 Q-03 and T00004 Q-04 are the same question; T00004 (Draft) already owns SAF extraction and should absorb it. Blocked on a product decision, plus the open question of how an item maps to a texture now that `ItemDef` has no `Icon` column.

**Revisit #4a if** a stakeholder demo is scheduled before #4b lands — greybox chrome reads as unfinished to a non-technical audience even though it is fully functional.

<!-- Run history -->
- v1.2 — 2026-10-26 — Finding #4 corrected (severity rested on a false claim), split into #4a / #4b; #4a accepted as-is, #4b out of scope — APPROVED WITH COMMENTS
- v1.1 — 2026-10-26 — fix pass: Findings #1, #2, #3 and #6 closed; #4 open (needs art) — CHANGES REQUIRED
- v1 — 2026-10-26 — initial design review: CHANGES REQUIRED (1 CRITICAL, 3 HIGH, 2 MEDIUM, 2 LOW)
