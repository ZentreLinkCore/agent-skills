# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | R00001 (shaiya-mobile) |
| Investigation Type | Bug |
| Severity | LOW — a placeholder label that fails the project's conservative contrast measure (4.43:1) but renders at 4.76:1 over its current backing plate |
| Affected Area | combat HUD · `StatusHud` target frame · frontend (Unity UI / TextMeshPro, builder-generated prefab) |
| Branch Analyzed | R00001, working tree at `3e09a89` plus the uncommitted design-review fix pass v1.1 |
| Investigation Date | 2026-10-31 |
| Investigation Run | v2 — new issue: target level label contrast, found by `/webkit-fix R00001 --design-review` (v1 page-badge allocation is fixed; see the run history) |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED

### Summary

The target frame's "Lv. 70" label is white on `CardPalette.TargetAccent` `(0.85, 0.25, 0.25)`. That's **4.43:1** under the project's own measure (`CardPalette.ContrastRatio`, opaque colour), just under the 4.5:1 label rule. No test caught it, because `TargetAccent` was never added to `CardPalette.LabelBearingSurfaces`, the list `CardPaletteContrastTests` checks.

The fix: darken the token to `(0.80, 0.22, 0.22)` (**5.01:1**) and add it to that list, so the existing contrast test guards it from now on.

---

## 2. Issue Description

- **Reported Symptom:** "Lv. 70" on the target portrait measures 4.42:1 (white on red). It was reported as an additional issue in the `/webkit-fix R00001 --design-review` summary, 2026-10-31.
- **Expected Behavior:** Every white label sits on a surface that clears `CardPalette.MinLabelContrast = 4.5f` (`Assets/Scripts/UI/CardPalette.cs:21`), measured on the opaque colour (`CardPalette.cs:97`: "Alpha is ignored … the opaque colour is the conservative case for a white label"). This is WCAG 2.1 SC 1.4.3 for normal text; the label is 32 units = 12.2 dp.
- **Actual Behavior:**
  - `TargetLevel` (`Color.white`, `CardUIPrefabBuilder.cs:173`) is a child of `TargetPortrait` (`:163`), covering its bottom 35 %.
  - `TargetPortrait` is `CardPalette.TargetAccent` = `(0.85, 0.25, 0.25, 0.95)` (`:145`, `CardPalette.cs:68`).
  - White on that colour is **4.427:1** opaque. Composited at a = 0.95 over the frame's `SurfaceCard` plate, it is 4.761:1.
- **Steps to Reproduce:**
  1. Read `TargetPortrait`'s `m_Color` from `Assets/Prefabs/UI/Hud/StatusHud.prefab`: `{r: 0.85, g: 0.25, b: 0.25, a: 0.95}`, no sprite.
  2. Compute `CardPalette.ContrastRatio(Color.white, CardPalette.TargetAccent)`: 4.427.
  3. Compare with `CardPalette.MinLabelContrast` (4.5): it fails.
- **Reproduced:** YES. Computed 2026-10-31 with the WCAG formula `CardPalette` uses, from the serialized prefab colour (read-only Python over the YAML; no code run against the project).
- **Frequency and Reach:** Always, wherever the target frame shows (every landscape and portrait layout). The text is currently placeholder ("Lv. 70", spec 1.1 FR-09 / EC-08) until T00006 supplies a target.
- **First Seen:** `63f6227` (R00001) introduced the colour as a literal. The design-review fix pass moved it into `CardPalette.TargetAccent` unchanged, and deliberately left it out of `LabelBearingSurfaces`.

**Error / log excerpt:**

```text
None — measured value: white on (0.85, 0.25, 0.25) = 4.427:1 < CardPalette.MinLabelContrast 4.5
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | The target-portrait red is too light for a white label under the project's measure | `CardPalette.cs:68` `TargetAccent = (0.85, 0.25, 0.25, 0.95)`; computed 4.427:1 against `MinLabelContrast` 4.5 (`:21`) | Confirmed |
| H2 | The contrast test should have caught it | `CardPaletteContrastTests.EveryLabelBearingSurface_MeetsWcagAa` (`CardPaletteContrastTests.cs:17`) iterates only `LabelBearingSurfaces` (`CardPalette.cs:83-95`), which lists PortraitFrame and MapSurface but not TargetAccent | Confirmed: the token carries a label but is not registered, so nothing measures it |
| H3 | The rendered label actually fails | At a = 0.95 the red composites with the `SurfaceCard` plate behind it (`CardUIPrefabBuilder.cs:133`) to 4.761:1, which passes. Rendered contrast depends on the plate staying dark and the alpha staying high. | Ruled out for today's rendering; the failure is against the project's conservative rule |
| H4 | `HudStyleBuilder` restyles the target portrait (sprite or tint) and changes the colour | `grep TargetPortrait Assets/Editor/HudStyleBuilder.cs`: no match; the prefab shows `m_Sprite: {fileID: 0}` and the builder colour | Ruled out |
| H5 | The label is large text (WCAG 3:1 threshold) | 32 units = 12.2 dp at 2.625 u/dp (`CanvasMetrics.cs:41`), well below 18 pt / 14 pt bold | Ruled out: the normal-text 4.5:1 applies |

### Root Cause

`CardPalette.TargetAccent` `(0.85, 0.25, 0.25)` is a label-bearing surface (it carries `TargetLevel`) but is too light for white text: 4.43:1 against the 4.5:1 rule. Because it was never added to `LabelBearingSurfaces`, the project's contrast test cannot see it.

### Evidence

- [`shaiya-mobile/Assets/Scripts/UI/CardPalette.cs:68`](../../../../shaiya-mobile/Assets/Scripts/UI/CardPalette.cs#L68) — `TargetAccent = new(0.85f, 0.25f, 0.25f, 0.95f)`, 4.43:1 with white.
- [`shaiya-mobile/Assets/Scripts/UI/CardPalette.cs:83-95`](../../../../shaiya-mobile/Assets/Scripts/UI/CardPalette.cs#L83) — `LabelBearingSurfaces` has no `TargetAccent` entry.
- [`shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs:145, 163, 173`](../../../../shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs#L145) — the portrait takes `TargetAccent`, the level label is its child, and the label is white.
- `shaiya-mobile/Assets/Prefabs/UI/Hud/StatusHud.prefab` — `TargetPortrait` `m_Color: {r: 0.85, g: 0.25, b: 0.25, a: 0.95}`, `m_Sprite: {fileID: 0}`.

### Cause Chain

`TargetAccent` chosen at 4.43:1 → not registered in `LabelBearingSurfaces` → `CardPaletteContrastTests` never measures it → a white label ships on a surface below the project's 4.5:1 rule.

### Confidence

High — the colour, the label colour and the parent/child relation are read from source and the built prefab, and the ratio comes from the same formula `CardPalette.ContrastRatio` implements.

### Specification Check

N/A — the spec sets no colours. The governing rule is the project's design standard, `CardPalette.MinLabelContrast` and `LabelBearingSurfaces` (T00003, extended in design-review v1 Finding #7). The code deviates from that rule, so the fix is in the code.

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `shaiya-mobile/Assets/Scripts/UI/CardPalette.cs` | 68, 83-95 | Root cause: token value, and the missing test registration |
| `shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs` | 145, 163-173 | Applies the token to `TargetPortrait` and puts the white label on it |
| `shaiya-mobile/Assets/Prefabs/UI/Hud/StatusHud.prefab` | `TargetPortrait` `m_Color` | Symptom surface (builder output) |
| `shaiya-mobile/Assets/Tests/EditMode/UI/CardPaletteContrastTests.cs` | 17 | The guard that will cover it once registered |

### Affected Data

- **Tables / models:** None.
- **Already-affected records:** None.
- **Read-only query to find them:**

```sql
N/A — no persisted data affected
```

### Affected Endpoints and Views

- `Bootstrap.unity` → `HUDCanvas` → `StatusHud/TargetFrame/TargetPortrait/TargetLevel`, in both orientations.

### Dependencies

- `CardPalette.TargetAccent` is used only at `CardUIPrefabBuilder.cs:145` (`grep -rn TargetAccent Assets`).
- The target HP bar uses `CardPalette.BarHp`, not this token, so it is unaffected.
- `CardPaletteContrastTests` iterates `LabelBearingSurfaces`; adding an entry adds one assertion.

---

## 5. Recommended Solution

### Approach

Darken the token just enough to clear the rule with margin, and register it so the existing test guards it from now on.

### Changes

| File | Change |
| --- | --- |
| `shaiya-mobile/Assets/Scripts/UI/CardPalette.cs` | `TargetAccent = new(0.85f, 0.25f, 0.25f, 0.95f)` → `new(0.80f, 0.22f, 0.22f, 0.95f)` (5.01:1 with white, opaque); update its doc comment to say it carries the white target-level label. Add `("TargetAccent", TargetAccent),` to `LabelBearingSurfaces`. |
| `shaiya-mobile/Assets/Prefabs/UI/Hud/StatusHud.prefab` (+ scene) | Regenerate with `Shaiya/Build Scaffold Assets` (`ShaiyaMobile.Editor.ScaffoldBuilder.BuildAll`) so the portrait carries the new colour. |

### Why This Approach

- **It fixes the cause in the token,** the one place the colour lives (design-review v1 Finding #7 moved it there).
- **It reuses the existing guard** (`LabelBearingSurfaces` + `CardPaletteContrastTests`) instead of a one-off test, so a future change to the token is checked automatically.
- **It's the smallest change that keeps the look:** a slightly deeper red with the same hue family, not a redesign of the target frame.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Reuse `CardPalette.BarHp` (5.37:1) for the portrait | It passes, but couples the target placeholder to the HP-bar colour; a later HP-bar change would silently restyle the portrait. |
| Dark label on the red (like the AUTO fix) | Every other label in the top HUD is white; one dark label on a red disc would be the odd one out, for a 0.07 shortfall. |
| Accept it, since rendered contrast is 4.76:1 over the plate | That passes only while the plate stays dark and the alpha stays 0.95. The project's rule measures the opaque colour precisely so labels don't depend on what sits behind them. |
| Move the level label off the portrait onto the `SurfaceCard` plate | A layout change to the frame; larger than needed. |

### Data Correction

Not needed.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | Low | Colour-only change on one token with one user (`CardUIPrefabBuilder.cs:145`). `CardPaletteContrastTests` re-checks every surface; `HudDesignTests` re-checks the top HUD after the rebuild. |
| Data / migration | Low | None. |
| Deployment | Low | Requires the builder re-run so the prefab carries the new value; no config. |
| Rollback | Low | Revert the two lines in `CardPalette.cs` and re-run the builder. |

---

## 7. Fix Plan

- [x] Darken `TargetAccent` to `(0.80, 0.22, 0.22, 0.95)` and update its doc comment — `shaiya-mobile/Assets/Scripts/UI/CardPalette.cs`
- [x] Add `("TargetAccent", TargetAccent)` to `LabelBearingSurfaces` — `shaiya-mobile/Assets/Scripts/UI/CardPalette.cs`
- [x] Rebuild the assets (`ScaffoldBuilder.BuildAll`) — `shaiya-mobile/Assets/Prefabs/UI/Hud/StatusHud.prefab`, `Bootstrap.unity`

**Effort:** trivial (two lines plus a builder re-run)

### Verification Checklist

- [x] With only step 2 applied (registration before the colour change), `CardPaletteContrastTests.EveryLabelBearingSurface_MeetsWcagAa` fails on `TargetAccent` (4.43). After step 1 it passes (5.01).
- [x] Unity batch EditMode and PlayMode suites pass (`Unity.exe -batchmode -projectPath shaiya-mobile -runTests -testPlatform EditMode|PlayMode`).
- [x] `StatusHud.prefab` `TargetPortrait` `m_Color` reads `{r: 0.8, g: 0.22, b: 0.22, a: 0.95}` after the rebuild.

---

## 8. Other Findings

- None.

---

## 9. Resolution

Fixed 2026-10-31 by `/webkit-fix R00001 --investigation` on branch `R00001` (uncommitted, on top of `3e09a89` and the uncommitted design-review fix pass).

- **Change:** `shaiya-mobile/Assets/Scripts/UI/CardPalette.cs`: `TargetAccent` `(0.85, 0.25, 0.25, 0.95)` → `(0.80, 0.22, 0.22, 0.95)` (5.01:1 with white), doc comment updated, and `("TargetAccent", TargetAccent)` added to `LabelBearingSurfaces`. Assets rebuilt with `ShaiyaMobile.Editor.ScaffoldBuilder.BuildAll`.
- **Before the fix:** with only the registration applied, `CardPaletteContrastTests.EveryLabelBearingSurface_MeetsWcagAa` failed with "TargetAccent is 4.43:1 against the white label; WCAG AA needs 4.5:1".
- **After the fix (batch, Unity 6000.6.7f1):**
  - `StatusHud.prefab` `TargetPortrait` `m_Color: {r: 0.8, g: 0.22, b: 0.22, a: 0.95}`.
  - EditMode 109/109; PlayMode 57/57, 0 skipped.
- **Spec:** §14 review finding recorded (Minor).

<!-- Run history -->
- v1 — 2026-10-31 — page badge label allocated on every tap (AC-17). Root cause: Editor-only `char[]` + `string` copy inside `TMP_Text.SetCharArray` (`TMP_Text.cs:3053-3055`). Fixed by `/webkit-fix R00001 --investigation` (committed in `3e09a89`): cached per-page strings assigned through `TMP_Text.text` (`CombatActionWheel.cs`), and the page-badge AC-17 test un-ignored; 2/4 `InputAllocationTests` failing before, EditMode 101/101 and PlayMode 57/57 after. Spec §14 recorded. — ✅ ROOT CAUSE CONFIRMED, Fixed
